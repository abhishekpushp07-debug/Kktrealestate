"""Phase J4: files pipeline — resumable chunked uploads (init → 5 MB parts with sha256 → complete), magic-byte + extension allow-list,
image variants (320/1024/2048 WebP, EXIF stripped) in an isolated background job, signed URLs (15 min) for private files, immutable content-hash
variant names with long cache headers, streaming downloads, retention/legal hold. Raw storage keys never leave the API."""

import asyncio
import contextlib
import hashlib
import hmac
import io
import logging
import os
import tempfile
import time
import uuid
from datetime import datetime, timedelta, timezone

import requests
from bson import Binary
from fastapi import APIRouter, Depends, Header, Request
from fastapi.responses import StreamingResponse
from starlette.concurrency import run_in_threadpool

import storage
import supa
from core import company_scope as cs
from db import db
from deps import ensure_project_access, get_current_user, has_full_scope, require
from services import clock, file_access, heic, signing
from services import emergency_lock as EL
from services import kyc_files as kyc
from services.filesig import sniff
from services.image_guard import DECODE, MAX_PIXELS, check_pixels  # noqa: F401 — SEC-003 (re-exported)
from utils import ApiError, client_ip, write_audit

log = logging.getLogger("files")
router = APIRouter(tags=["files"])
PART_SIZE = 5 * 1024 * 1024
MAX_SIZE = 500 * 1024 * 1024
LINK_TTL_S = 900
ALLOWED = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".pdf": "application/pdf",
    ".heic": "image/heic",
    ".mp4": "video/mp4",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
}
SIGS_EXTRA = {
    "video/mp4": lambda b: b[4:8] == b"ftyp",
    "image/heic": lambda b: b[4:8] == b"ftyp",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": lambda b: b[:2] == b"PK",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": lambda b: b[:2] == b"PK",
}
VARIANT_MIMES = ("image/jpeg", "image/png", "image/webp")
VARIANTS = {"thumb": 320, "medium": 1024, "large": 2048}


_sign = signing.sign  # fail closed on a missing secret (services.signing)


KYC_TTL_S = 60  # 3SB REQ-519: KYC links live 60 s


def signed_url(fid: str, ttl: int = LINK_TTL_S, company_id: str = "") -> str:
    exp = int(time.time()) + ttl
    return f"/api/files/{fid}/download?exp={exp}&c={company_id}&sig={_sign(f'{company_id}:{fid}', exp)}"


def variant_url(fid: str, name: str, company_id: str = "", ttl: int = LINK_TTL_S) -> str:
    exp = int(time.time()) + ttl
    return f"/api/media/v/{fid}/{name}?exp={exp}&c={company_id}&sig={_sign(f'{company_id}:{fid}:{name}', exp)}"


def _variants(f: dict) -> dict:
    names = f.get("variant_names") or {}
    if any(str(v).startswith("sb:") for v in names.values()):  # 3SB: thumb 320 + display 1,600 behind signed links
        ttl = KYC_TTL_S if f.get("kind") in kyc.KYC_KINDS else LINK_TTL_S
        out = {k: variant_url(f["id"], k, f.get("company_id") or "", ttl) for k in names}
        if "display" in out:
            out.setdefault("medium", out["display"])
            out.setdefault("large", out["display"])
        return out
    out = {k: f"/api/files/variants/{v}" for k, v in names.items()}
    if "display" in out:  # 3V-D r1: a HEIC's JPEG display version stands in for medium / large
        out.setdefault("medium", out["display"])
        out.setdefault("large", out["display"])
    return out


def present(f: dict, user: dict | None = None, revealed: bool = False) -> dict:
    """Public shape: never the storage key. Variants are addressed by immutable content-hash names.
    Z.2 / SEC-002: a KYC file carries links only when the caller passed kyc.gate (permission + one audited
    kyc.file_reveal) and says `revealed`; otherwise it is masked (no url / variants, `locked`)."""
    out = {k: v for k, v in f.items() if k not in ("_id", "storage_key", "legacy_storage_key")}
    out["variants"] = _variants(f)
    out.pop("variant_names", None)
    if f.get("content_type") == heic.HEIC and "display" in (f.get("variant_names") or {}):
        out["is_image"] = True  # 3V-D r1: galleries show the JPEG display version of a HEIC photo
    if f.get("kind") in kyc.KYC_KINDS and not revealed:
        # masked entry: id, kind, status, timestamps, links — never filename/size/hash/thumbnail/url
        keep = (
            "id",
            "kind",
            "entity_type",
            "entity_id",
            "customer_id",
            "booking_id",
            "created_at",
            "is_active",
            "is_sensitive",
            "variants_state",
            "version",
        )
        return {**{k: out.get(k) for k in keep}, "filename": "Masked", "locked": True, "variants": {}, "url": None}
    out["url"] = signed_url(
        f["id"], KYC_TTL_S if f.get("kind") in kyc.KYC_KINDS else LINK_TTL_S, f.get("company_id") or ""
    )
    out["provider"] = "supabase" if str(f.get("storage_key") or "").startswith("sb:") else "emergent"
    return out


def _verify(head: bytes, filename: str, declared: str) -> str:
    ext = os.path.splitext(filename or "")[1].lower()
    if ext not in ALLOWED:
        raise ApiError(
            415, f"File type {ext or '(none)'} is not allowed", "FILE_TYPE_NOT_ALLOWED", {"allowed": sorted(ALLOWED)}
        )
    mime = ALLOWED[ext]
    ok = (
        sniff(head, mime)
        if mime in ("image/jpeg", "image/png", "image/webp", "application/pdf")
        else SIGS_EXTRA[mime](head)
    )
    if not ok:
        raise ApiError(415, "File content does not match its extension (magic bytes)", "FILE_SIGNATURE_MISMATCH")
    if mime.startswith("image/"):
        check_pixels(head)
    return mime


# ---- resumable upload ---------------------------------------------------------------------------------------------
def check_init(body: dict, user: dict) -> tuple[int, str, str]:
    """Size / type / KYC permission rules shared by the server upload (init) and the 3SB direct upload (sign)."""
    size = int(body.get("size") or 0)
    if size <= 0 or size > MAX_SIZE:
        raise ApiError(413, "File must be between 1 byte and 500 MB", "FILE_TOO_LARGE")
    ext = os.path.splitext(body.get("filename") or "")[1].lower()
    if ext not in ALLOWED:
        raise ApiError(
            415, f"File type {ext or '(none)'} is not allowed", "FILE_TYPE_NOT_ALLOWED", {"allowed": sorted(ALLOWED)}
        )
    kind = body.get("kind", "document")
    if supa.routing_on():  # 3SB REQ-521: the Supabase plan's per-file limit applies to every upload path
        cap = supa.buckets()[supa.bucket_for(kind, ALLOWED[ext])]["limit"]
        if size > cap:
            raise ApiError(
                413, f"File must be {cap // (1024 * 1024)} MB or smaller", "FILE_TOO_LARGE", {"max_bytes": cap}
            )
    if (
        kind in kyc.KYC_KINDS
    ):  # Z.2: co-applicant KYC — same permission as adding a co-applicant, 10 MB, PDF/JPG/PNG/HEIC only
        if "sales.customer.edit" not in user["permissions"]:
            raise ApiError(403, "Missing permission: sales.customer.edit", "FORBIDDEN")
        if body.get("entity_type") != "co_applicant" or not body.get("entity_id"):
            raise ApiError(
                422, "KYC files attach to a co-applicant (entity_type=co_applicant, entity_id)", "VALIDATION_ERROR"
            )
        if size > kyc.KYC_MAX:
            raise ApiError(413, "KYC file must be 10 MB or smaller", "FILE_TOO_LARGE")
        if ext not in kyc.KYC_EXT:
            raise ApiError(
                415, "KYC files: PDF, JPG, PNG or HEIC", "FILE_TYPE_NOT_ALLOWED", {"allowed": list(kyc.KYC_EXT)}
            )
    return size, ext, kind


@router.post("/uploads/init", status_code=201)
async def upload_init(body: dict, request: Request, user: dict = Depends(get_current_user)):
    size, ext, kind = check_init(body, user)
    uid = uuid.uuid4().hex
    parts = (size + PART_SIZE - 1) // PART_SIZE
    doc = {
        "id": uid,
        "user_id": user["id"],
        "company_id": user.get("company_id"),
        "filename": body["filename"],
        "size": size,
        "parts": parts,
        "part_size": PART_SIZE,
        "received": {},
        "entity_type": body.get("entity_type"),
        "entity_id": body.get("entity_id"),
        "project_id": body.get("project_id"),
        "kind": kind,
        "caption": body.get("caption"),
        "customer_id": body.get("customer_id"),
        "booking_id": body.get("booking_id"),
        "state": "uploading",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "expires_at": (datetime.now(timezone.utc) + timedelta(days=1)).isoformat(),
    }
    await db.uploads.insert_one({**doc})
    doc.pop("_id", None)
    return {**doc, "received_parts": []}


@router.get("/uploads/{upload_id}")
async def upload_status(upload_id: str, user: dict = Depends(get_current_user)):
    u = await db.uploads.find_one({"id": upload_id, "user_id": user["id"]}, {"_id": 0})
    if not u:
        raise ApiError(404, "Upload not found or expired", "NOT_FOUND")
    return {**u, "received_parts": sorted(int(k) for k in u["received"])}


@contextlib.contextmanager
def _storage_errors(what: str):
    """Unreachable / failing object storage → the same 502 STORAGE_ERROR envelope as document uploads (not a bare 500)."""
    try:
        yield
    except requests.RequestException as e:
        log.warning("object storage %s failed: %s", what, e)
        raise ApiError(502, f"Object storage {what} failed: {e}", "STORAGE_ERROR") from e


async def _parts_ttl():
    """R0 (3S follow-up): resumable parts live in a deletable Mongo collection (24 h TTL), never in object storage."""
    await db.upload_parts.create_index("created_at", expireAfterSeconds=24 * 3600)
    await db.upload_parts.create_index([("upload_id", 1), ("n", 1)], unique=True)


async def _part(upload_id: str, n: int) -> bytes:
    d = await db.upload_parts.find_one({"upload_id": upload_id, "n": n}, {"data": 1})
    if not d:
        raise ApiError(409, f"Part {n} expired or missing — resend it", "UPLOAD_INCOMPLETE", {"missing": [n]})
    return bytes(d["data"])


async def _assemble(upload_id: str, parts: int, spool) -> tuple[str, int]:
    total, size = hashlib.sha256(), 0
    for i in range(1, parts + 1):
        chunk = await _part(upload_id, i)
        total.update(chunk)
        size += len(chunk)
        await asyncio.to_thread(spool.write, chunk)
    return total.hexdigest(), size


@router.put("/uploads/{upload_id}/parts/{n}")
async def upload_part(
    upload_id: str, n: int, request: Request, x_part_sha256: str = Header(...), user: dict = Depends(get_current_user)
):
    u = await db.uploads.find_one({"id": upload_id, "user_id": user["id"]}, {"_id": 0})
    if not u or u["state"] != "uploading":
        raise ApiError(404, "Upload not found or already completed", "NOT_FOUND")
    if n < 1 or n > u["parts"]:
        raise ApiError(422, f"Part {n} out of range 1..{u['parts']}", "VALIDATION_ERROR")
    h = hashlib.sha256()
    buf = bytearray()
    async for chunk in request.stream():
        h.update(chunk)
        buf += chunk
        if len(buf) > PART_SIZE:
            raise ApiError(413, "Part exceeds 5 MB", "FILE_TOO_LARGE")
    size = len(buf)
    if h.hexdigest() != x_part_sha256.lower():
        raise ApiError(422, "Part hash mismatch — resend this part", "PART_HASH_MISMATCH", {"part": n})
    await _parts_ttl()
    await db.upload_parts.replace_one(
        {"upload_id": upload_id, "n": n},
        {"upload_id": upload_id, "n": n, "data": Binary(bytes(buf)), "created_at": datetime.now(timezone.utc)},
        upsert=True,
    )
    del buf
    await db.uploads.update_one({"id": upload_id}, {"$set": {f"received.{n}": {"size": size, "sha256": h.hexdigest()}}})
    return {"part": n, "size": size, "received_parts": sorted(int(k) for k in u["received"]) + [n]}


def file_doc(u: dict, fid: str, mime: str, size: int, sha: str, key: str, user: dict) -> dict:
    """One files record shape for the server upload and the 3SB direct upload."""
    is_kyc = u.get("kind") in kyc.KYC_KINDS
    return {
        "id": fid,
        "company_id": u["company_id"],
        "entity_type": u["entity_type"],
        "entity_id": u["entity_id"],
        "project_id": u["project_id"],
        "kind": u["kind"],
        "caption": u.get("caption"),
        "customer_id": u.get("customer_id"),
        "booking_id": u.get("booking_id"),
        "is_sensitive": is_kyc,
        "filename": u["filename"],
        "content_type": mime,
        "size": size,
        "sha256": sha,
        "storage_key": key,
        "is_image": mime in VARIANT_MIMES,
        "variant_names": {},
        "variants_state": "pending" if mime in VARIANT_MIMES or mime == heic.HEIC else "n/a",
        "legal_hold": False,
        "retention_until": None,
        "uploaded_by": user["id"],
        "created_at": datetime.now(timezone.utc).isoformat(),
        "version": 1,
        "is_active": True,
    }


@router.post("/uploads/{upload_id}/complete", status_code=201)
async def upload_complete(upload_id: str, request: Request, user: dict = Depends(get_current_user)):
    u = await db.uploads.find_one({"id": upload_id, "user_id": user["id"]}, {"_id": 0})
    if not u or u["state"] != "uploading":
        raise ApiError(404, "Upload not found or already completed", "NOT_FOUND")
    missing = [i for i in range(1, u["parts"] + 1) if str(i) not in u["received"]]
    if missing:
        raise ApiError(409, f"{len(missing)} part(s) missing", "UPLOAD_INCOMPLETE", {"missing": missing[:50]})
    first = await _part(upload_id, 1)
    mime = _verify(first[:4096], u["filename"], None)
    ext = os.path.splitext(u["filename"])[1].lower()
    folder = "kyc" if u.get("kind") in kyc.KYC_KINDS else "photos" if mime in VARIANT_MIMES else "files"  # 3S ledger
    key = f"{folder}/{upload_id[:2]}/{upload_id}{ext}"
    spool = tempfile.TemporaryFile()  # request-scoped: final object PUT with exact length
    try:
        sha, size = await _assemble(upload_id, u["parts"], spool)  # R0: from the temp part store
        if size != u["size"]:
            raise ApiError(422, f"Assembled size {size} ≠ declared {u['size']}", "VALIDATION_ERROR")
        if mime in VARIANT_MIMES:  # 3S REQ-470: photos kept at ≤ 2,560 px long side (original kept if already smaller)
            spool, mime, size, sha, ext = await asyncio.to_thread(_fit_photo, spool, mime, size, sha, ext)
            key = f"{folder}/{upload_id[:2]}/{upload_id}{ext}"
        spool.seek(0)
        if (
            supa.routing_on()
        ):  # 3SB: uploaded files live in Supabase (content-hash path); this is the server fallback path
            bucket = supa.bucket_for(u.get("kind"), mime)
            same = await supa.find_same(db, u["company_id"], bucket, sha)
            key = supa.key(
                bucket, same or supa.object_path(u["company_id"], supa.kind_dir(u.get("kind"), mime), sha, ext)
            )
            if not same:
                await storage.put_stream(key, spool, mime, size, sha)
        else:
            same = await asyncio.to_thread(storage.find_by_hash, sha)  # 3S REQ-469: same content → stored once
            if same:
                key = same
            else:
                with _storage_errors("upload"):
                    await storage.put_stream(key, spool, mime, size, sha)
    finally:
        spool.close()
    fid = str(uuid.uuid4())
    is_kyc = u.get("kind") in kyc.KYC_KINDS
    doc = file_doc(u, fid, mime, size, sha, key, user)
    async with storage.kept_if_saved({"path": key, "deduped": bool(same)}):
        await db.files.insert_one({**doc})
    if is_kyc:  # one live file per co-applicant + kind: a re-upload replaces (soft) the previous one
        await db.files.update_many(
            {
                "entity_type": "co_applicant",
                "entity_id": u["entity_id"],
                "kind": u["kind"],
                "is_active": True,
                "id": {"$ne": fid},
            },
            {"$set": {"is_active": False, "deleted_at": doc["created_at"], "replaced_by": fid}},
        )
    await db.uploads.update_one({"id": upload_id}, {"$set": {"state": "completed", "file_id": fid}})
    await db.upload_parts.delete_many({"upload_id": upload_id})  # one final object only; parts gone
    await write_audit(
        user,
        "kyc.upload" if is_kyc else "file.upload",
        u["entity_type"] or "file",
        u["entity_id"] or fid,
        after={"file_id": fid, "filename": u["filename"], "size": size, "sha256": sha, "kind": u["kind"]},
        ip=client_ip(request),
    )
    if key.startswith("sb:"):
        from services import media

        asyncio.create_task(media.after_confirm(fid))
    elif doc["is_image"] or mime == heic.HEIC:
        asyncio.create_task(variants_job([fid]))
    return present(doc, user)


MAX_SIDE = 2560


def _fit_photo(spool, mime: str, size: int, sha: str, ext: str):
    """3S REQ-470: a photo longer than 2,560 px is resized and re-encoded (JPEG q85; WebP stays WebP); the original is
    kept when it is already within the limit or the re-encode would not be smaller."""
    from PIL import Image, ImageOps

    spool.seek(0)
    try:
        with Image.open(spool) as im:
            if max(im.size) <= MAX_SIDE:
                return spool, mime, size, sha, ext
            im = ImageOps.exif_transpose(im)
            im.thumbnail((MAX_SIDE, MAX_SIDE))
            out = io.BytesIO()
            if mime == "image/webp":
                im.save(out, "WEBP", quality=82, method=4)
                new_mime, new_ext = "image/webp", ".webp"
            else:
                im.convert("RGB").save(out, "JPEG", quality=85, optimize=True, progressive=True)
                new_mime, new_ext = "image/jpeg", ".jpg"
    except Exception:  # noqa: BLE001 — not decodable: store as uploaded
        return spool, mime, size, sha, ext
    data = out.getvalue()
    if len(data) >= size:
        return spool, mime, size, sha, ext
    spool.close()
    new = tempfile.TemporaryFile()
    new.write(data)
    return new, new_mime, len(data), hashlib.sha256(data).hexdigest(), new_ext


def fit_photo_bytes(data: bytes, mime: str) -> tuple[bytes, str]:
    """REQ-470 for in-memory photo uploads (project photos): same rule as `_fit_photo`."""
    spool = tempfile.TemporaryFile()
    spool.write(data)
    out, new_mime, _, _, _ = _fit_photo(spool, mime, len(data), "", "")
    out.seek(0)
    got = out.read()
    out.close()
    return got, new_mime


# ---- variants job -----------------------------------------------------------------------------------------------------
def _make_variants(data: bytes) -> dict:
    """PIL: decode, drop EXIF (re-encode without metadata), resize, WebP → object storage under immutable content-hash names."""
    from PIL import Image, ImageOps

    names = {}
    with Image.open(io.BytesIO(data)) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")  # orientation applied, then EXIF discarded
        for name, px in VARIANTS.items():
            v = im.copy()
            v.thumbnail((px, px))
            buf = io.BytesIO()
            v.save(buf, "WEBP", quality=82, method=4)
            out = buf.getvalue()
            fname = f"{hashlib.sha256(out).hexdigest()}.webp"
            storage._put(f"variants/{fname}", out, "image/webp")
            names[name] = fname
    return names


def _heic_display(data: bytes) -> dict:
    """REQ-730: the HEIC original stays; JPEG `thumb` (320 px) + `display` (1,600 px) variants (content-hash names)."""
    names = {}
    for n, px in (("thumb", 320), ("display", heic.DISPLAY_PX)):
        jpg = heic.to_jpeg(data, px)
        fname = f"{hashlib.sha256(jpg).hexdigest()}.jpg"
        storage._put(f"variants/{fname}", jpg, "image/jpeg")
        names[n] = fname
    return names


async def variants_job(file_ids: list[str]) -> dict:
    """Per-file isolation: a corrupt image marks that file failed and the batch continues (job_runs record)."""
    from services import job_runs

    async def gen():
        for fid in file_ids:
            f = await db.files.find_one({"id": fid}, {"_id": 0})
            if f:
                yield f

    async def one(f):
        if f.get("content_type") == heic.HEIC and not heic.ready():
            await db.files.update_one({"id": f["id"]}, {"$set": {"variants_state": "original_only"}})
            return 1
        data, _ = await storage.get_object(f["storage_key"])  # bounded by one image, not by collection size
        try:
            async with DECODE:
                make = _heic_display if f.get("content_type") == heic.HEIC else _make_variants
                names = await asyncio.to_thread(make, data)
            await db.files.update_one({"id": f["id"]}, {"$set": {"variant_names": names, "variants_state": "ready"}})
        except Exception:
            await db.files.update_one({"id": f["id"]}, {"$set": {"variants_state": "failed"}})
            raise
        return 1

    return await job_runs.run_isolated("IMAGE_VARIANTS", gen(), one, item_id=lambda f: f["id"])


# ---- read / serve -------------------------------------------------------------------------------------------------------
@router.get("/files")
async def list_files(
    entity_type: str | None = None,
    entity_id: str | None = None,
    project_id: str | None = None,
    kind: str | None = None,
    customer_id: str | None = None,
    cursor: str | None = None,
    limit: int = 60,
    request: Request = None,
    user: dict = Depends(get_current_user),
):
    q = {"company_id": user.get("company_id"), "is_active": True}
    for k, v in (("entity_type", entity_type), ("entity_id", entity_id), ("project_id", project_id), ("kind", kind)):
        if v:
            q[k] = {"$in": v.split(",")} if "," in v else v
    if customer_id:
        q["customer_id"] = customer_id
    for pid in (project_id or "").split(","):  # SEC1: another project's files → 404
        if pid:
            ensure_project_access(user, pid)
    if not has_full_scope(user):  # SEC1: the person's projects + company-level files (no project)
        q["$and"] = [{"project_id": {"$in": [*(user.get("project_scope") or []), None]}}]
    if kind == "kyc" or (kind and set(kind.split(",")) <= set(kyc.KYC_KINDS)):
        q["kind"] = {"$in": list(kyc.KYC_KINDS)} if kind == "kyc" else q["kind"]
        if "sales.customer.view" not in user["permissions"]:
            raise ApiError(403, "Missing permission: sales.customer.view", "FORBIDDEN")
    if cursor:
        q["created_at"] = {"$lt": cursor}
    limit = max(1, min(limit, 200))
    rows = await db.files.find(q, {"_id": 0}).sort([("created_at", -1)]).limit(limit + 1).to_list(limit + 1)
    more = len(rows) > limit
    rows = rows[:limit]
    next_cursor = rows[-1]["created_at"] if more and rows else None
    rows = [f for f in rows if await file_access.can_view(user, f)]  # 3V-C: links only for viewable parents
    sb = [
        v
        for f in rows
        if f.get("kind") not in kyc.KYC_KINDS
        for v in (f.get("variant_names") or {}).values()
        if str(v).startswith("sb:")
    ]
    if sb:  # 3SB: one signing call per bucket for the whole page, so each thumbnail redirect is a cache hit
        with contextlib.suppress(ApiError):
            await supa.prewarm(sb, LINK_TTL_S)
    ip, items = client_ip(request), []
    for f in rows:  # SEC-002: every KYC link issued is gated and audited (one kyc.file_reveal per file listed)
        shown = f.get("kind") in kyc.KYC_KINDS and kyc.can_open(user)
        if shown:
            await kyc.gate(user, f, ip)
        items.append(present(f, user, revealed=shown))
    return {"items": items, "next_cursor": next_cursor}


@router.get("/files/variants/{name}")
async def variant(name: str):
    """Immutable content-hash name → cache forever. Variants carry no EXIF and are public-safe renditions."""
    jpg = name.endswith(".jpg") and len(name) == 68  # 3V-D: HEIC display version
    if not (jpg or (name.endswith(".webp") and len(name) == 69)) or "/" in name:
        raise ApiError(404, "Not found", "NOT_FOUND")
    if cs.LOCKED:  # EL1 REQ-1376: only while some company is locked, one read names the variant's company
        with cs.platform("EL1: a variant name names its file, and the file its company"):
            f = await db.files.find_one({"$or": [{f"variant_names.{k}": name} for k in ("thumb", "medium", "large", "display")]},
                                        {"_id": 0, "company_id": 1})  # fmt: skip
        EL.gone((f or {}).get("company_id"))
    try:
        body = await run_in_threadpool(storage.open_object, f"variants/{name}")
    except storage.ObjectMissing:
        log.warning("variant %s: stored object missing", name)
        raise ApiError(404, "File not available", "FILE_SOURCE_MISSING") from None
    return StreamingResponse(
        body,
        media_type="image/jpeg" if jpg else "image/webp",
        headers={"Cache-Control": "public, max-age=31536000, immutable"},
    )


@router.get("/files/{file_id}")
async def file_meta(file_id: str, request: Request, user: dict = Depends(get_current_user)):
    f = await db.files.find_one(
        {"id": file_id, "company_id": user.get("company_id"), "is_active": {"$ne": False}}, {"_id": 0}
    )
    if not f:
        raise ApiError(404, "File not found", "NOT_FOUND")
    await file_access.ensure_view(user, f)  # 3V-C REQ-725: the parent record's own view rule
    shown = f.get("kind") in kyc.KYC_KINDS and kyc.can_open(user)
    if shown:
        await kyc.gate(user, f, client_ip(request))
    return present(f, user, revealed=shown)  # non-reveal users get the masked shape (kind / status / completeness only)


@router.get("/files/{file_id}/url")
async def file_url(file_id: str, request: Request, user: dict = Depends(get_current_user)):
    f = await db.files.find_one(
        {"id": file_id, "company_id": user.get("company_id")},
        {
            "_id": 0,
            "id": 1,
            "kind": 1,
            "entity_id": 1,
            "customer_id": 1,
            "entity_type": 1,
            "project_id": 1,
            "company_id": 1,
        },
    )
    if not f:
        raise ApiError(404, "File not found", "NOT_FOUND")
    await file_access.ensure_view(user, f)  # 3V-C REQ-725: a signed link only after the parent record's view rule
    if (
        f.get("kind") in kyc.KYC_KINDS
    ):  # signed links for KYC files are issued only to permitted users, every issue audited
        await kyc.gate(user, f, client_ip(request))
    ttl = KYC_TTL_S if f.get("kind") in kyc.KYC_KINDS else LINK_TTL_S
    return {"url": signed_url(file_id, ttl, user.get("company_id") or ""), "expires_in_s": ttl}


@router.get("/files/{file_id}/download")
async def download(file_id: str, request: Request, exp: int | None = None, sig: str | None = None, c: str = ""):
    if not exp or not sig or exp < time.time() or not hmac.compare_digest(sig, _sign(f"{c}:{file_id}", exp)):
        raise ApiError(401 if not sig else 403, "Link expired or invalid; request a fresh one", "FILE_LINK_INVALID")
    __import__("supa").note_host(  # 3V-D r2: a valid signed link on the allowed host verifies the site
        request.headers.get("x-forwarded-host") or request.headers.get("host") or "",
        request.url.path,
        "signed link on host",
    )
    # MC3-r1: a no-user signed link runs as the company its signature binds (never the home default)
    EL.gone(c)  # EL1 REQ-1376: a locked company's signed link answers as not found
    cs.set_company(c or None)
    f = await db.files.find_one({"id": file_id, "company_id": c}, {"_id": 0})
    if not f:
        raise ApiError(404, "File not found", "NOT_FOUND")
    safe = f["filename"].replace('"', "")
    if str(f.get("storage_key") or "").startswith("sb:"):  # 3SB: straight from Supabase on a short-lived link
        from fastapi.responses import RedirectResponse

        import supa

        ttl = KYC_TTL_S if f.get("kind") in kyc.KYC_KINDS else LINK_TTL_S
        b, p = supa.split(f["storage_key"])
        try:
            return RedirectResponse(
                await supa.sign_view(b, p, ttl, download=safe), 307, headers={"Cache-Control": "no-store"}
            )
        except (supa.Rejected, ApiError):  # the Supabase object is gone: the kept Emergent original, if any
            if not f.get("legacy_storage_key"):
                log.warning("file %s (company %s): Supabase object missing", file_id, c)
                raise ApiError(404, "File not available", "FILE_SOURCE_MISSING") from None
            log.warning("file %s: Supabase object missing, serving the Emergent original", file_id)
            f["storage_key"] = f["legacy_storage_key"]
    try:
        body = await run_in_threadpool(storage.open_object, f["storage_key"])
    except storage.ObjectMissing:
        log.warning("file %s (company %s): stored object %s missing", file_id, c, f["storage_key"])
        raise ApiError(404, "File not available", "FILE_SOURCE_MISSING") from None
    return StreamingResponse(
        body,
        media_type=f["content_type"],
        headers={
            "Content-Disposition": f'attachment; filename="{safe}"',
            "Content-Length": str(f["size"]),
            "Cache-Control": "private, no-store",
            "X-Content-Type-Options": "nosniff",
        },
    )


@router.patch("/files/{file_id}")
async def patch_file(
    file_id: str, body: dict, request: Request, user: dict = Depends(require("construction.photo.upload"))
):
    f = await db.files.find_one({"id": file_id, "company_id": user.get("company_id")}, {"_id": 0})
    if not f:
        raise ApiError(404, "File not found", "NOT_FOUND")
    allowed = {k: body[k] for k in ("caption", "legal_hold", "retention_until", "kind") if k in body}
    await db.files.update_one({"id": file_id}, {"$set": allowed, "$inc": {"version": 1}})
    await write_audit(
        user,
        "file.update",
        "file",
        file_id,
        before={k: f.get(k) for k in allowed},
        after=allowed,
        ip=client_ip(request),
    )
    return present({**f, **allowed})


@router.delete("/files/{file_id}")
async def delete_file(file_id: str, request: Request, user: dict = Depends(require("construction.photo.upload"))):
    f = await db.files.find_one({"id": file_id, "company_id": user.get("company_id")}, {"_id": 0})
    if not f:
        raise ApiError(404, "File not found", "NOT_FOUND")
    if f.get("legal_hold") or (f.get("retention_until") and f["retention_until"] > clock.today_iso()):
        raise ApiError(409, "File is under legal hold / retention and cannot be deleted", "FILE_RETAINED")
    await db.files.update_one(
        {"id": file_id}, {"$set": {"is_active": False, "deleted_at": datetime.now(timezone.utc).isoformat()}}
    )
    await write_audit(user, "file.delete", "file", file_id, before={"filename": f["filename"]}, ip=client_ip(request))
    return {"ok": True}


async def storage_usage() -> list[dict]:
    """System Health: per-project bytes/files (active files)."""
    rows = await db.files.aggregate(
        [
            {"$match": {"is_active": True}},
            {"$group": {"_id": "$project_id", "files": {"$sum": 1}, "bytes": {"$sum": "$size"}}},
            {"$sort": {"bytes": -1}},
            {"$limit": 50},
        ]
    ).to_list(50)
    names = {
        p["id"]: p["name"]
        for p in await db.projects.find(
            {"id": {"$in": [r["_id"] for r in rows if r["_id"]]}}, {"_id": 0, "id": 1, "name": 1}
        ).to_list(None)
    }
    return [
        {"project_id": r["_id"], "project": names.get(r["_id"], "—"), "files": r["files"], "bytes": r["bytes"]}
        for r in rows
    ]
