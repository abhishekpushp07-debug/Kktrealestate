"""ERP side: Service Requests, Notices, Construction Photos, document sharing flag. Phase 5."""

import logging

import requests
from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from pydantic import Field

import supa
from core import company_scope as cs
from db import db
from deps import ensure_project_access, project_scope_filter, require, require_any
from services import emergency_lock as EL
from services import heic
from services.filesig import sniff
from services.signing import photo_link as _photo_link
from storage import kept_if_saved, put_object
from utils import (
    ApiError,
    ListParams,
    StrictModel,
    base_doc,
    client_ip,
    get_or_404,
    now_iso,
    paginate,
    search_filter,
    write_audit,
)

log = logging.getLogger(__name__)
router = APIRouter(tags=["support"])
SR_STATUSES = ["New", "In Progress", "Awaiting Customer", "Resolved", "Closed"]


# ---------- Service requests ----------
def _no_keys(sr: dict) -> dict:
    """Attachments are opened through /attachments/{idx}: the storage key never leaves the server."""
    for a in [*(sr.get("attachments") or []), *(x for m in sr.get("thread") or [] for x in m.get("attachments") or [])]:
        a.pop("storage_key", None)
    return sr


@router.get("/service-requests")
async def list_sr(
    params: ListParams = Depends(),
    status: str | None = None,
    priority: str | None = None,
    assigned_to: str | None = None,
    project_id: str | None = None,
    customer_id: str | None = None,
    category: str | None = None,
    overdue: bool = False,
    user: dict = Depends(require("service.ticket.view")),
):
    q = {
        "company_id": user["company_id"],
        **project_scope_filter(user),
        **search_filter(params.search, ["ticket_number", "subject", "customer_name", "booking_number", "flat_number"]),
    }
    for k, v in (
        ("status", status),
        ("priority", priority),
        ("assigned_to", assigned_to),
        ("project_id", project_id),
        ("customer_id", customer_id),
        ("category", category),
    ):
        if v:
            q[k] = v
    if overdue:
        q.update({"status": {"$in": ["New", "In Progress"]}, "sla_due_at": {"$lt": now_iso()}})
    res = await paginate(
        db.service_requests,
        q,
        params,
        params.sort_spec(["created_at", "sla_due_at", "priority", "status", "ticket_number"], default="-created_at"),
    )
    counts = await db.service_requests.aggregate(
        [
            {"$match": {"company_id": user["company_id"], **project_scope_filter(user)}},
            {"$group": {"_id": "$status", "n": {"$sum": 1}}},
        ]
    ).to_list(None)
    res["status_counts"] = {c["_id"]: c["n"] for c in counts}
    for sr in res.get("items") or []:
        _no_keys(sr)
    return res


@router.get("/service-requests/categories")
async def sr_categories(user: dict = Depends(require("service.ticket.view"))):
    return {
        "items": await db.service_categories.find({"company_id": user["company_id"], "is_active": True}, {"_id": 0})
        .sort("order", 1)
        .to_list(50)
    }


@router.get("/service-requests/{sr_id}")
async def get_sr(sr_id: str, user: dict = Depends(require("service.ticket.view"))):
    return _no_keys(
        await get_or_404(
            db.service_requests,
            sr_id,
            "Service request",
            {"company_id": user["company_id"], **project_scope_filter(user)},
        )
    )


@router.get("/service-requests/{sr_id}/attachments/{idx}")
async def sr_attachment(sr_id: str, idx: int, user: dict = Depends(require("service.ticket.view"))):
    from fastapi import Response

    from storage import get_object

    sr = await get_or_404(
        db.service_requests, sr_id, "Service request", {"company_id": user["company_id"], **project_scope_filter(user)}
    )
    atts = [a for m in sr.get("thread") or [] for a in (m.get("attachments") or [])]
    if idx < 0 or idx >= len(atts):
        raise ApiError(404, "Attachment not found", "NOT_FOUND")
    a = atts[idx]
    data, mime = await get_object(a["storage_key"])
    return Response(
        content=data,
        media_type=a.get("mime") or mime,
        headers={"Content-Disposition": f'inline; filename="{a["name"]}"'},
    )


class SRCreateIn(StrictModel):
    customer_id: str
    booking_id: str
    category: str
    priority: str = "Medium"
    subject: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=3, max_length=4000)
    assigned_to: str | None = None  # REQ-224: front desk picks the assignee


@router.post("/service-requests", status_code=201)
async def create_sr(body: SRCreateIn, request: Request, user: dict = Depends(require("service.ticket.create"))):
    from routers.portal import create_service_request

    c = await get_or_404(db.customers, body.customer_id, "Customer", {"company_id": user["company_id"]})
    b = await get_or_404(db.bookings, body.booking_id, "Booking", {"company_id": user["company_id"]})
    if body.customer_id != b["customer_id"] and body.customer_id not in (b.get("co_applicant_customer_ids") or []):
        raise ApiError(422, "That booking does not belong to this customer", "VALIDATION_ERROR")
    sr = await create_service_request(
        user["company_id"],
        c,
        b,
        body.category,
        body.priority,
        body.subject,
        body.description,
        [],
        "staff",
        user["name"],
        user["id"],
    )
    if body.assigned_to:
        await get_or_404(db.users, body.assigned_to, "User", {"company_id": user["company_id"]})
        await db.service_requests.update_one({"id": sr["id"]}, {"$set": {"assigned_to": body.assigned_to}})
        sr["assigned_to"] = body.assigned_to
    return sr


class SRReplyIn(StrictModel):
    message: str
    internal: bool = False
    status: str | None = None


@router.post("/service-requests/{sr_id}/reply")
async def reply_sr(sr_id: str, body: SRReplyIn, request: Request, user: dict = Depends(require("service.ticket.edit"))):
    sr = await get_or_404(db.service_requests, sr_id, "Service request", {"company_id": user["company_id"]})
    msg = {
        "by": "staff",
        "author_name": user["name"],
        "author_id": user["id"],
        "message": body.message.strip(),
        "attachments": [],
        "at": now_iso(),
        "internal": body.internal,
    }
    upd = {"updated_at": now_iso()}
    push = {"thread": msg}
    if body.status and body.status in SR_STATUSES and body.status != sr["status"]:
        upd["status"] = body.status
        if body.status == "Resolved":
            upd["resolved_at"] = now_iso()
        if body.status == "Closed":
            upd["closed_at"] = now_iso()
        push["stage_history"] = {"from": sr["status"], "to": body.status, "at": now_iso(), "by": user["name"]}
    elif not body.internal and sr["status"] == "New":
        upd["status"] = "In Progress"
        push["stage_history"] = {"from": "New", "to": "In Progress", "at": now_iso(), "by": user["name"]}
    await db.service_requests.update_one({"id": sr_id}, {"$push": push, "$set": upd, "$inc": {"version": 1}})
    if not body.internal:
        from services.portal_notify import notify_customer

        await notify_customer(
            sr["company_id"],
            sr["customer_id"],
            "ticket.reply",
            f"Reply on {sr['ticket_number']}",
            f"{sr.get('subject', '')} · {user['name']} replied",
            sr.get("booking_id"),
            "service_request",
            sr_id,
        )
    await write_audit(
        user,
        "service.internal_note" if body.internal else "service.reply",
        "service_request",
        sr_id,
        after={
            "ticket_number": sr["ticket_number"],
            "status": upd.get("status", sr["status"]),
            "customer_id": sr["customer_id"],
        },
        ip=client_ip(request),
    )
    return _no_keys(await db.service_requests.find_one({"id": sr_id}, {"_id": 0}))


class SRAssignIn(StrictModel):
    assigned_to: str | None
    priority: str | None = None


@router.post("/service-requests/{sr_id}/assign")
async def assign_sr(
    sr_id: str, body: SRAssignIn, request: Request, user: dict = Depends(require("service.ticket.assign"))
):
    sr = await get_or_404(db.service_requests, sr_id, "Service request", {"company_id": user["company_id"]})
    upd = {"assigned_to": body.assigned_to, "updated_at": now_iso()}
    if body.priority in ("Low", "Medium", "High"):
        upd["priority"] = body.priority
    await db.service_requests.update_one({"id": sr_id}, {"$set": upd, "$inc": {"version": 1}})
    await write_audit(
        user,
        "service.assign",
        "service_request",
        sr_id,
        after={
            "ticket_number": sr["ticket_number"],
            "assigned_to": body.assigned_to,
            "subject": sr["subject"],
            "customer_name": sr["customer_name"],
        },
        ip=client_ip(request),
    )
    return _no_keys(await db.service_requests.find_one({"id": sr_id}, {"_id": 0}))


class SRStatusIn(StrictModel):
    status: str
    note: str | None = None


@router.post("/service-requests/{sr_id}/status")
async def status_sr(
    sr_id: str,
    body: SRStatusIn,
    request: Request,
    user: dict = Depends(require_any("service.ticket.close", "service.ticket.reopen", "service.ticket.edit")),
):
    if body.status not in SR_STATUSES:
        raise ApiError(422, "Invalid status", "VALIDATION_ERROR")
    sr = await get_or_404(db.service_requests, sr_id, "Service request", {"company_id": user["company_id"]})
    upd = {"status": body.status, "updated_at": now_iso()}
    if body.status == "Resolved":
        upd["resolved_at"] = now_iso()
        if body.note:
            upd["resolution_note"] = body.note
    if body.status == "Closed":
        upd["closed_at"] = now_iso()
    push = {
        "stage_history": {
            "from": sr["status"],
            "to": body.status,
            "at": now_iso(),
            "by": user["name"],
            **({"note": body.note} if body.note else {}),
        }
    }
    if body.note:
        push["thread"] = {
            "by": "staff",
            "author_name": user["name"],
            "message": body.note,
            "internal": True,
            "at": now_iso(),
            "attachments": [],
        }
    await db.service_requests.update_one({"id": sr_id}, {"$set": upd, "$push": push, "$inc": {"version": 1}})
    await write_audit(
        user,
        "service.status",
        "service_request",
        sr_id,
        before={"status": sr["status"]},
        after={"status": body.status, "ticket_number": sr["ticket_number"], "customer_id": sr["customer_id"]},
        ip=client_ip(request),
    )
    return _no_keys(await db.service_requests.find_one({"id": sr_id}, {"_id": 0}))


async def sla_breach_job():
    now = now_iso()
    async for sr in db.service_requests.find(
        {"status": {"$in": ["New", "In Progress"]}, "sla_due_at": {"$lt": now}, "sla_breached": {"$ne": True}},
        {"_id": 0},
    ).batch_size(500):
        await db.service_requests.update_one({"id": sr["id"]}, {"$set": {"sla_breached": True}})
        await write_audit(
            {"id": "system", "name": "SLA job", "company_id": sr["company_id"]},
            "service.sla_breach",
            "service_request",
            sr["id"],
            after={
                "ticket_number": sr["ticket_number"],
                "assigned_to": sr.get("assigned_to"),
                "subject": sr["subject"],
                "customer_name": sr["customer_name"],
            },
            ip=None,
        )


# ---------- Notices ----------
class NoticeIn(StrictModel):
    title: str
    body: str
    version: int | None = None
    project_ids: list[str] = []
    publish_at: str | None = None
    expires_at: str | None = None
    pinned: bool = False
    is_active: bool = True


@router.get("/notices")
async def list_notices(user: dict = Depends(require("construction.notice.view"))):
    return {
        "items": await db.notices.find({"company_id": user["company_id"]}, {"_id": 0})
        .sort([("pinned", -1), ("publish_at", -1)])
        .to_list(200)
    }


async def _notice_doc(body: NoticeIn, user: dict) -> dict:
    names = (
        [
            p["name"]
            for p in await db.projects.find({"id": {"$in": body.project_ids}}, {"_id": 0, "name": 1}).to_list(None)
        ]
        if body.project_ids
        else []
    )
    return {**body.model_dump(exclude={"version"}), "publish_at": body.publish_at or now_iso(), "project_names": names}


@router.post("/notices", status_code=201)
async def create_notice(body: NoticeIn, request: Request, user: dict = Depends(require("construction.notice.create"))):
    for pid in body.project_ids:  # SEC1: a notice for another project → 404, nothing written (none = company-wide)
        ensure_project_access(user, pid)
    doc = {**base_doc(user, user["company_id"]), **await _notice_doc(body, user)}
    await db.notices.insert_one(doc)
    doc.pop("_id", None)
    await write_audit(user, "notice.create", "notice", doc["id"], after={"title": doc["title"]}, ip=client_ip(request))
    from services.portal_notify import notify_customer

    bq = {
        "company_id": user["company_id"],
        "status": "Active",
        **({"project_id": {"$in": body.project_ids}} if body.project_ids else {}),
    }
    seen = set()
    async for b in db.bookings.find(bq, {"_id": 0, "customer_id": 1, "co_applicant_customer_ids": 1}).batch_size(500):
        for cid in [b["customer_id"], *(b.get("co_applicant_customer_ids") or [])]:
            if cid not in seen:
                seen.add(cid)
                await notify_customer(
                    user["company_id"],
                    cid,
                    "notice.published",
                    f"Notice: {doc['title']}",
                    ", ".join(doc.get("project_names") or []) or "All projects",
                    None,
                    "notice",
                    doc["id"],
                )
    return doc


@router.patch("/notices/{notice_id}")
async def update_notice(
    notice_id: str, body: NoticeIn, request: Request, user: dict = Depends(require("construction.notice.edit"))
):
    await get_or_404(db.notices, notice_id, "Notice", {"company_id": user["company_id"]})
    await db.notices.update_one(
        {"id": notice_id}, {"$set": {**await _notice_doc(body, user), "updated_at": now_iso()}, "$inc": {"version": 1}}
    )
    await write_audit(user, "notice.update", "notice", notice_id, after={"title": body.title}, ip=client_ip(request))
    return await db.notices.find_one({"id": notice_id}, {"_id": 0})


@router.delete("/notices/{notice_id}")
async def delete_notice(notice_id: str, request: Request, user: dict = Depends(require("construction.notice.delete"))):
    r = await db.notices.delete_one({"id": notice_id, "company_id": user["company_id"]})
    if not r.deleted_count:
        raise ApiError(404, "Notice not found", "NOT_FOUND")
    await write_audit(user, "notice.delete", "notice", notice_id, ip=client_ip(request))
    return {"ok": True}


# ---------- Construction photos ----------
@router.get("/blocks/{block_id}/photos")
async def list_photos(block_id: str, user: dict = Depends(require("construction.photo.view"))):
    await get_or_404(db.blocks, block_id, "Tower", {"company_id": user["company_id"]})  # SEC-001: own company only
    items = (
        await db.construction_photos.find(
            {"block_id": block_id, "company_id": user["company_id"], "is_active": True},
            {"_id": 0, "storage_key": 0, "display_key": 0},
        )
        .sort([("milestone_seq", 1), ("order", 1)])
        .to_list(500)
    )
    for p in items:
        p["erp_url"] = _photo_link(p["id"], user["company_id"])
    return {"items": items}


@router.get("/photos/{photo_id}/img")
async def photo_img(photo_id: str, request: Request, exp: int = 0, sig: str = "", c: str = "", size: str | None = None):
    """Signed (10 min) staff view of a construction photo; a record whose file is gone answers a clean 404."""
    import hmac
    import time

    import requests as rq
    from fastapi.responses import Response

    from routers.files import _sign
    from services.thumbs import SIZES, get_variant

    if not exp or exp < time.time() or not hmac.compare_digest(sig, _sign(f"photo:{c}:{photo_id}", exp)):
        raise ApiError(403, "Link expired or invalid; request a fresh one", "FILE_LINK_INVALID")
    __import__("supa").note_host(  # 3V-D r2: a valid signed link on the allowed host verifies the site
        request.headers.get("x-forwarded-host") or request.headers.get("host") or "",
        request.url.path,
        "signed link on host",
    )
    # MC3-r1: a no-user signed link runs as the company its signature binds (never the home default)
    EL.gone(c)  # EL1 REQ-1376: a locked company's signed link answers as not found
    cs.set_company(c or None)
    m = await db.construction_photos.find_one(
        {"id": photo_id, "company_id": c, "is_active": True},
        {"_id": 0, "storage_key": 1, "mime": 1, "legacy_storage_key": 1, "display_key": 1, "display_mime": 1},
    )
    if not m:
        raise ApiError(404, "Not found", "NOT_FOUND")
    if m.get("display_key") and size not in SIZES:  # 3V-D r1: a HEIC original is shown as its JPEG display version
        m.update(storage_key=m["display_key"], mime=m["display_mime"], legacy_storage_key=None)
    if str(m["storage_key"]).startswith(supa.PREFIX):  # Supabase: redirect to a cached signed link, no proxying
        out = await _sb_photo(m["storage_key"], size if size in SIZES else None)
        if out is not None:
            return out
        if not m.get("legacy_storage_key"):
            raise ApiError(404, "Photo file is missing from storage", "PHOTO_SOURCE_MISSING")
        log.warning("photo %s: Supabase object missing, serving the kept Emergent original", photo_id)
        m["storage_key"] = m["legacy_storage_key"]
    try:
        data, ctype = await get_variant(m["storage_key"], size if size in SIZES else None)
    except rq.HTTPError as e:
        if e.response is not None and e.response.status_code == 404:
            raise ApiError(404, "Photo file is missing from storage", "PHOTO_SOURCE_MISSING") from e
        raise
    return Response(
        data,
        media_type=ctype if size in SIZES else (m.get("mime") or ctype),
        headers={"Cache-Control": "private, max-age=600"},
    )


async def _sb_photo(key: str, size: str | None):
    """Signed (cached) Supabase link for the photo or its variant; a missing variant is made once, then linked.
    None when the Supabase original itself is missing (the caller falls back to the kept Emergent original)."""
    from fastapi.responses import RedirectResponse

    from services.thumbs import get_variant, variant_key

    k = variant_key(key, size) if size else key
    try:
        url = await supa.sign_view(*supa.split(k), 600)
    except (supa.Rejected, ApiError):
        if not size:
            return None
        try:
            await get_variant(key, size)  # creates the variant in Supabase
            url = await supa.sign_view(*supa.split(k), 600)
        except (supa.Rejected, ApiError, requests.HTTPError):
            k = key
            try:
                url = await supa.sign_view(*supa.split(k), 600)  # cannot make one: show the original
            except (supa.Rejected, ApiError):
                return None
    return RedirectResponse(url, 307, headers=supa.cache_header(*supa.split(k), 600, False))


@router.post("/blocks/{block_id}/milestones/{seq}/photos", status_code=201)
async def upload_photos(
    block_id: str,
    seq: int,
    request: Request,
    files: list[UploadFile] = File(...),
    caption: str = Form(""),
    taken_on: str | None = Form(None),
    visible_to_customers: bool = Form(True),
    show_on_website: bool = Form(False),
    user: dict = Depends(require("construction.photo.upload")),
):
    blk = await get_or_404(db.blocks, block_id, "Block", {"company_id": user["company_id"]})
    out = []
    n = await db.construction_photos.count_documents({"block_id": block_id, "milestone_seq": seq})
    for f in files:
        data = await f.read()
        is_heic = heic.is_heic(data)  # 3V-D r1: phone photos (HEIC/HEIF) keep the original + a JPEG display version
        mime = heic.HEIC if is_heic else f.content_type
        if (
            not data
            or len(data) > 10 * 1024 * 1024
            or not (is_heic or ((f.content_type or "").startswith("image/") and sniff(data, f.content_type)))
        ):
            raise ApiError(422, "Images only (JPG/PNG/WEBP/HEIC), max 10 MB", "UNSUPPORTED_MEDIA")
        import secrets

        key = f"construction/{blk['project_id']}/{block_id}/{seq}/{secrets.token_hex(10)}-{f.filename}"
        disp = await heic.store_display(key, data) if is_heic else None
        res = await put_object(key, data, mime)
        n += 1
        doc = {
            **base_doc(user, user["company_id"]),
            "project_id": blk["project_id"],
            "block_id": block_id,
            "milestone_seq": seq,
            "storage_key": res["path"],
            "mime": mime,
            "size": len(data),
            **({"display_key": disp["path"], "display_mime": "image/jpeg"} if disp else {}),
            "caption": caption,
            "taken_on": taken_on,
            "visible_to_customers": visible_to_customers,
            "show_on_website": show_on_website,
            "order": n,
        }
        doc["url"] = f"/api/public/media/photo/{doc['id']}"
        async with kept_if_saved(res, *([disp] if disp else [])):
            await db.construction_photos.insert_one(doc)
        try:  # after the record: a thumbnail never outlives a failed save
            from services.thumbs import ensure_thumb

            await ensure_thumb(res["path"], data)
        except Exception:  # thumbnails are best-effort; full image still served
            logging.getLogger(__name__).debug("ignored non-fatal error", exc_info=True)
        doc.pop("_id", None)
        out.append(doc)
    await write_audit(
        user,
        "construction.photo_upload",
        "block",
        block_id,
        after={"milestone_seq": seq, "count": len(out)},
        ip=client_ip(request),
    )
    return {"items": out}


class PhotoPatchIn(StrictModel):
    caption: str | None = None
    version: int | None = None
    taken_on: str | None = None
    visible_to_customers: bool | None = None
    show_on_website: bool | None = None
    order: int | None = None


@router.patch("/photos/{photo_id}")
async def patch_photo(
    photo_id: str, body: PhotoPatchIn, request: Request, user: dict = Depends(require("construction.photo.upload"))
):
    p = await get_or_404(db.construction_photos, photo_id, "Photo", {"company_id": user["company_id"]})
    upd = {k: v for k, v in body.model_dump(exclude={"version"}).items() if v is not None}
    await db.construction_photos.update_one({"id": photo_id}, {"$set": {**upd, "updated_at": now_iso()}})
    await write_audit(
        user,
        "construction.photo_update",
        "block",
        p["block_id"],
        before={k: p.get(k) for k in upd},
        after=upd,
        ip=client_ip(request),
    )
    return await db.construction_photos.find_one({"id": photo_id}, {"_id": 0})


@router.delete("/photos/{photo_id}")
async def delete_photo(photo_id: str, request: Request, user: dict = Depends(require("construction.photo.delete"))):
    p = await get_or_404(db.construction_photos, photo_id, "Photo", {"company_id": user["company_id"]})
    await db.construction_photos.update_one({"id": photo_id}, {"$set": {"is_active": False, "deleted_at": now_iso()}})
    await write_audit(user, "construction.photo_delete", "block", p["block_id"], ip=client_ip(request))
    return {"ok": True}


class NoteIn(StrictModel):
    progress_note: str
    version: int | None = None


@router.patch("/blocks/{block_id}/milestones/{seq}/note")
async def milestone_note(
    block_id: str, seq: int, body: NoteIn, request: Request, user: dict = Depends(require("construction.stage.update"))
):
    blk = await get_or_404(db.blocks, block_id, "Block", {"company_id": user["company_id"]})
    ms = blk.get("milestones") or []
    for m in ms:
        if m["seq"] == seq:
            m["progress_note"] = body.progress_note
    await db.blocks.update_one({"id": block_id}, {"$set": {"milestones": ms, "updated_at": now_iso()}})
    await write_audit(
        user,
        "construction.progress_note",
        "block",
        block_id,
        after={"milestone_seq": seq, "progress_note": body.progress_note},
        ip=client_ip(request),
    )
    return {"ok": True}


# ---------- Document sharing flag ----------
class ShareIn(StrictModel):
    shared_with_customer: bool
    version: int | None = None


@router.patch("/documents/{doc_id}/share")
async def share_document(
    doc_id: str, body: ShareIn, request: Request, user: dict = Depends(require("sales.customer.edit"))
):
    d = await get_or_404(db.documents, doc_id, "Document", {"company_id": user["company_id"]})
    if body.shared_with_customer and d.get("is_sensitive"):
        raise ApiError(409, "Sensitive KYC documents cannot be shared with the portal", "SENSITIVE_DOCUMENT")
    await db.documents.update_one(
        {"id": doc_id}, {"$set": {"shared_with_customer": body.shared_with_customer, "updated_at": now_iso()}}
    )
    await write_audit(
        user,
        "document.share",
        "document",
        doc_id,
        after={"shared_with_customer": body.shared_with_customer},
        ip=client_ip(request),
    )
    return {"ok": True, "shared_with_customer": body.shared_with_customer}
