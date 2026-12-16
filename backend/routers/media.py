"""3SB: direct browser uploads to Supabase (permission check → signed upload URL / TUS → confirm), signed variant links,
admin jobs (buckets, migration, integrity, orphan clean-up). The service key never leaves the backend."""

import asyncio
import os
import re
import time
import uuid
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse

import storage
import supa
from core import company_scope as cs
from db import db
from deps import get_current_user, require
from routers import files as F
from services import emergency_lock as EL
from services import kyc_files as kyc
from services import media
from utils import ApiError, client_ip, now_iso, write_audit

router = APIRouter(prefix="/media", tags=["media"])
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def _now() -> datetime:
    return datetime.now(UTC)


@router.get("/limits")
async def limits(user: dict = Depends(get_current_user)):
    """REQ-521: what the upload control shows (per-file limit of the plan; KYC 10 MB)."""
    if not supa.routing_on():
        return {"provider": "emergent", "max_bytes": F.MAX_SIZE, "kyc_max_bytes": kyc.KYC_MAX}
    b = supa.buckets()
    return {
        "provider": "supabase",
        "max_bytes": b["kkt-media"]["limit"],
        "kyc_max_bytes": b["kkt-kyc"]["limit"],
        "resumable_over_bytes": supa.TUS_MIN,
    }


@router.post("/uploads/sign", status_code=201)
async def sign(body: dict, request: Request, user: dict = Depends(get_current_user)):
    """REQ-517: permission + type + size checked here, then a short-lived signed upload URL (TUS over 6 MB).
    Same content already stored for the company → linked again at once (REQ-520)."""
    if not supa.routing_on():
        return {"mode": "server"}  # keys not set: the browser uses the server upload path
    size, ext, kind = F.check_init(body, user)
    mime = F.ALLOWED[ext]
    bucket = supa.bucket_for(kind, mime)
    cap = supa.buckets()[bucket]["limit"]
    if size > cap:
        raise ApiError(413, f"File must be {cap // (1024 * 1024)} MB or smaller", "FILE_TOO_LARGE", {"max_bytes": cap})
    sha = str(body.get("sha256") or "").lower()
    if not HEX64.match(sha):
        raise ApiError(422, "sha256 of the file is required", "VALIDATION_ERROR")
    cid = user.get("company_id")
    meta = {k: body.get(k) for k in ("entity_type", "entity_id", "project_id", "caption", "customer_id", "booking_id")}
    up = {
        "id": uuid.uuid4().hex,
        "user_id": user["id"],
        "company_id": cid,
        "filename": body["filename"],
        "size": size,
        "sha256": sha,
        "content_type": mime,
        "kind": kind,
        "bucket": bucket,
        **meta,
        "created_at": _now().isoformat(),
        "expires_at": (_now() + timedelta(days=1)).isoformat(),
    }
    same = await supa.find_same(db, cid, bucket, sha)
    if same:
        up.update({"path": same, "state": "signed", "deduped": True})
        await db.media_uploads.insert_one({**up})
        return {"mode": "done", "upload_id": up["id"]}
    up.update({"path": supa.object_path(cid, supa.kind_dir(kind, mime), sha, ext), "state": "signed"})
    s = await supa.sign_upload(bucket, up["path"])
    await db.media_uploads.insert_one({**up})
    return {
        "mode": "tus" if size > supa.TUS_MIN else "signed",
        "upload_id": up["id"],
        "signed_url": s["signed_url"],
        "token": s["token"],
        "tus_endpoint": supa.tus_endpoint(),
        "bucket": bucket,
        "object_name": up["path"],
        "content_type": mime,
        "chunk_size": supa.TUS_MIN,
    }


async def _reject(up: dict, err: ApiError):
    await db.media_uploads.update_one({"id": up["id"]}, {"$set": {"state": "rejected", "why": err.detail}})
    if not up.get("deduped") and not await media.in_use(supa.key(up["bucket"], up["path"]), but_upload=up["id"]):
        await supa.delete(up["bucket"], [up["path"]])
    raise err


@router.post("/uploads/{upload_id}/confirm", status_code=201)
async def confirm(upload_id: str, request: Request, user: dict = Depends(get_current_user)):
    """REQ-517: HEAD (size + type) and the first bytes (magic) — a wrong or short upload is rejected and removed.
    The full checksum, the 2,560 px fit and the variants run right after, in the background."""
    # atomic claim: a second (double-click / retry) confirm finds no "signed" row and cannot create a second file row
    up = await db.media_uploads.find_one_and_update(
        {"id": upload_id, "user_id": user["id"], "state": "signed"},
        {"$set": {"state": "confirming", "confirming_at": datetime.now(UTC).isoformat()}},
        projection={"_id": 0},
    )
    if not up:
        raise ApiError(404, "Upload not found or already confirmed", "NOT_FOUND")
    try:
        return await _confirm(up, request, user)
    except BaseException:
        await db.media_uploads.update_one({"id": upload_id, "state": "confirming"}, {"$set": {"state": "signed"}})
        raise


RESTAMP_MAX = 50 * 1024 * 1024


async def _restamp(up: dict, mime: str) -> None:
    """The browser chose the Content-Type of the PUT; store the server-detected magic type instead, so an image can
    never be served as text/html."""
    if up["size"] > RESTAMP_MAX:
        await _reject(up, ApiError(415, "Upload the file with its real content type", "FILE_SIGNATURE_MISMATCH"))
    data, _ = await supa.get(up["bucket"], up["path"])
    await supa.put(up["bucket"], up["path"], data, mime)


async def _confirm(up: dict, request: Request, user: dict):
    h, first = await asyncio.gather(  # one round trip, not two (cross-region)
        supa.head(up["bucket"], up["path"]),
        supa.read_range(up["bucket"], up["path"], 0, 65535),  # magic + image header (SEC-003 dimensions)
        return_exceptions=True,
    )
    if h is None or isinstance(h, BaseException):
        if isinstance(h, supa.Unavailable):
            raise h
        raise ApiError(409, "The file has not arrived yet — resume the upload", "UPLOAD_INCOMPLETE")
    if isinstance(first, BaseException):
        raise first
    if h["size"] != up["size"]:
        await _reject(up, ApiError(422, f"Uploaded size {h['size']} ≠ declared {up['size']}", "VALIDATION_ERROR"))
    try:
        mime = F._verify(first, up["filename"], None)
    except ApiError as e:
        await _reject(up, e)
    if (h["content_type"] or "").split(";")[0].strip().lower() != mime:  # hardening: the stored type is ours
        await _restamp(up, mime)
    key = supa.key(up["bucket"], up["path"])
    fid = str(uuid.uuid4())
    doc = F.file_doc(up, fid, mime, up["size"], up["sha256"], key, user)
    doc["hash_state"] = "verifying"
    async with storage.kept_if_saved({"path": key, "deduped": up.get("deduped"), "upload_id": up["id"]}):
        await db.files.insert_one({**doc})
    try:
        return await _after_insert(up, doc, fid, mime, request, user)
    except BaseException:
        await _undo_insert(doc)
        raise


async def _undo_insert(doc: dict) -> None:
    """A confirm that fails after the files row exists leaves no stray live row; a KYC file it displaced is live again."""
    fid = doc["id"]
    await db.files.update_one({"id": fid}, {"$set": {"is_active": False, "deleted_at": now_iso(), "rolled_back": True}})
    if doc["is_sensitive"]:
        await db.files.update_many(
            {"replaced_by": fid}, {"$set": {"is_active": True}, "$unset": {"deleted_at": "", "replaced_by": ""}}
        )


async def _after_insert(up: dict, doc: dict, fid: str, mime: str, request: Request, user: dict):
    upload_id = up["id"]
    if doc[
        "is_sensitive"
    ]:  # one live KYC file per co-applicant + kind: the newest wins, whatever order confirms finish
        live = {"entity_type": "co_applicant", "entity_id": up["entity_id"], "kind": up["kind"], "is_active": True}
        win = await db.files.find_one(live, {"_id": 0, "id": 1}, sort=[("created_at", -1), ("id", -1)])
        await db.files.update_many(
            {**live, "id": {"$ne": win["id"]}},
            {"$set": {"is_active": False, "deleted_at": doc["created_at"], "replaced_by": win["id"]}},
        )
    await db.media_uploads.update_one({"id": upload_id}, {"$set": {"state": "confirmed", "file_id": fid}})
    if not up.get("deduped"):
        await supa.ledger(db, up["bucket"], up["path"], up["size"], mime, up["sha256"], user["id"])
    await write_audit(
        user,
        "kyc.upload" if doc["is_sensitive"] else "file.upload",
        up.get("entity_type") or "file",
        up.get("entity_id") or fid,
        after={
            "file_id": fid,
            "filename": up["filename"],
            "size": up["size"],
            "sha256": up["sha256"],
            "provider": "supabase",
            "bucket": up["bucket"],
        },
        ip=client_ip(request),
    )
    asyncio.create_task(media.after_confirm(fid))
    return F.present(doc, user)


@router.get("/v/{file_id}/{name}")
async def variant(
    file_id: str, name: str, request: Request, exp: int | None = None, sig: str | None = None, c: str = ""
):
    """A picture variant behind a signed link (issued only inside a permission-checked file listing)."""
    import hmac

    if not exp or not sig or exp < time.time() or not hmac.compare_digest(sig, F._sign(f"{c}:{file_id}:{name}", exp)):
        raise ApiError(403, "Link expired or invalid; request a fresh one", "FILE_LINK_INVALID")
    __import__("supa").note_host(  # 3V-D r2: a valid signed link on the allowed host verifies the site
        request.headers.get("x-forwarded-host") or request.headers.get("host") or "",
        request.url.path,
        "signed link on host",
    )
    # MC3-r1: a no-user signed link runs as the company its signature binds (never the home default)
    EL.gone(c)  # EL1 REQ-1376: a locked company's signed link answers as not found
    cs.set_company(c or None)
    f = await db.files.find_one({"id": file_id, "company_id": c}, {"_id": 0, "variant_names": 1, "kind": 1})
    if f and f.get("kind") in kyc.KYC_KINDS and exp - time.time() > F.KYC_TTL_S:  # SEC-002: KYC links ≤ 60 s
        raise ApiError(403, "Link expired or invalid; request a fresh one", "FILE_LINK_INVALID")
    names = (f or {}).get("variant_names") or {}
    k = names.get(name) or names.get("display" if name in ("medium", "large") else name)
    if not k or not str(k).startswith(supa.PREFIX):
        raise ApiError(404, "Not found", "NOT_FOUND")
    sensitive = f.get("kind") in kyc.KYC_KINDS
    ttl = F.KYC_TTL_S if sensitive else F.LINK_TTL_S
    url = await supa.sign_view(*supa.split(k), ttl)
    return RedirectResponse(url, 307, headers=supa.cache_header(*supa.split(k), ttl, sensitive))


# ---- admin ---------------------------------------------------------------------------------------------------------
ADMIN = "admin.data.backup"


@router.post("/buckets")
async def buckets(request: Request, user: dict = Depends(require(ADMIN))):
    if why := await media.smoke_gate():
        raise ApiError(409, why, "SUPABASE_SMOKE_PENDING")
    out = await supa.ensure_buckets()
    await write_audit(user, "media.buckets", "settings", "supabase", after={"buckets": out}, ip=client_ip(request))
    return {"buckets": out}


@router.post("/switch-on")
async def switch_on(request: Request, user: dict = Depends(require(ADMIN))):
    """The start-up switch-on, by hand: verify buckets, then start / resume the one-time migration."""
    out = await media.switch_on()
    await write_audit(user, "media.switch_on", "settings", "supabase", after=out, ip=client_ip(request))
    return out


@router.post("/migrate", status_code=202)
async def migrate(request: Request, user: dict = Depends(require(ADMIN))):
    """REQ-522: one-time copy from Emergent storage (idempotent, resumable). Poll GET /media/migrate."""
    if not supa.active():
        raise ApiError(409, "Supabase is not connected yet", "SUPABASE_NOT_CONFIGURED")
    if why := await media.smoke_gate():
        raise ApiError(409, why, "SUPABASE_SMOKE_PENDING")
    if not media.start_migration():
        raise ApiError(409, "Migration already running", "ALREADY_RUNNING")
    await write_audit(user, "media.migrate", "settings", "supabase", after={"started": True}, ip=client_ip(request))
    return {"started": True}


@router.get("/migrate")
async def migrate_report(user: dict = Depends(require(ADMIN))):
    return ((await db.settings.find_one({"key": "media_migration"}, {"_id": 0, "value": 1})) or {}).get("value") or {
        "state": "never"
    }


@router.post("/integrity")
async def integrity(request: Request, user: dict = Depends(require(ADMIN))):
    out = await media.integrity_check()
    await write_audit(
        user, "media.integrity", "settings", "supabase", after={"missing": out["missing_count"]}, ip=client_ip(request)
    )
    return out


@router.post("/cleanup")
async def cleanup(request: Request, hours: float = 24, user: dict = Depends(require(ADMIN))):
    out = await media.cleanup_orphans(max(hours, 0 if os.environ.get("KKT_STORAGE_GUARD") == "1" else 24))
    await write_audit(user, "media.cleanup", "settings", "supabase", after=out, ip=client_ip(request))
    return out
