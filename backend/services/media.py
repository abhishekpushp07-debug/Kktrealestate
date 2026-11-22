"""3SB: Supabase media pipeline jobs — post-confirm verification + picture variants, 24 h orphan clean-up, nightly
integrity check, one-time migration from Emergent storage, System Health status."""

import asyncio
import hashlib
import io
import logging
from datetime import UTC, datetime, timedelta

import storage
import supa
from db import db

log = logging.getLogger("kkt.media")
VARIANTS = {"thumb": 320, "display": 1600}
MAX_SIDE = 2560
IMG = ("image/jpeg", "image/png", "image/webp")


def _now() -> str:
    return datetime.now(UTC).isoformat()


# ---- variants -----------------------------------------------------------------------------------------------------
def _render(data: bytes) -> dict[str, bytes]:
    from PIL import Image, ImageOps

    out = {}
    with Image.open(io.BytesIO(data)) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")  # orientation applied, EXIF dropped
        for name, px in VARIANTS.items():
            v = im.copy()
            v.thumbnail((px, px))
            buf = io.BytesIO()
            v.save(buf, "WEBP", quality=80 if px <= 320 else 82, method=4)
            out[name] = buf.getvalue()
    return out


def variant_path(path: str, name: str) -> str:
    return f"{path.rsplit('.', 1)[0]}.{name}.webp"


async def make_variants(bucket: str, path: str, data: bytes) -> dict[str, str]:
    """320 px thumb + 1,600 px display WebP, once, beside the original (KYC variants stay in kkt-kyc)."""
    names = {}
    for name, blob in (await asyncio.to_thread(_render, data)).items():
        vp = variant_path(path, name)
        await supa.put(bucket, vp, blob, "image/webp")
        await supa.ledger(db, bucket, vp, len(blob), "image/webp", hashlib.sha256(blob).hexdigest())
        names[name] = supa.key(bucket, vp)
    return names


def _fit(data: bytes, mime: str) -> tuple[bytes, str] | None:
    """3S REQ-470 kept: a photo longer than 2,560 px is re-encoded smaller (None when already within the limit)."""
    from PIL import Image, ImageOps

    with Image.open(io.BytesIO(data)) as im:
        if max(im.size) <= MAX_SIDE:
            return None
        im = ImageOps.exif_transpose(im)
        im.thumbnail((MAX_SIDE, MAX_SIDE))
        out = io.BytesIO()
        if mime == "image/webp":
            im.save(out, "WEBP", quality=82, method=4)
        else:
            im.convert("RGB").save(out, "JPEG", quality=85, optimize=True, progressive=True)
            mime = "image/jpeg"
    got = out.getvalue()
    return (got, mime) if len(got) < len(data) else None


async def _still_used(k: str, but: str | None = None) -> bool:
    q = {"storage_key": k}
    if but:
        q["id"] = {"$ne": but}
    return bool(await db.files.find_one(q, {"_id": 1}))


async def after_confirm(fid: str) -> None:
    """Background, after a direct upload is confirmed: full checksum, 2,560 px fit, variants. A wrong hash deactivates
    the record and removes the object (unless another record links the same content)."""
    f = await db.files.find_one({"id": fid}, {"_id": 0})
    if not f:
        return
    bucket, path = supa.split(f["storage_key"])
    try:
        sha, n = await supa.sha256_of(bucket, path)
        if sha != f["sha256"] or n != f["size"]:
            await db.files.update_one(
                {"id": fid}, {"$set": {"is_active": False, "hash_state": "mismatch", "deleted_at": _now()}}
            )
            if not await _still_used(f["storage_key"], fid):
                await supa.delete(bucket, [path])
            return
        upd = {"hash_state": "verified", "media_verified_at": _now()}
        if f.get("is_image") and f["content_type"] in IMG:
            data, _ = await supa.get(bucket, path)
            try:
                fit = await asyncio.to_thread(_fit, data, f["content_type"])
            except Exception:  # noqa: BLE001 — not decodable: kept as uploaded, variants below mark it failed
                fit = None
            if fit:
                data, mime = fit
                nsha = hashlib.sha256(data).hexdigest()
                npath = supa.object_path(
                    f["company_id"], supa.kind_dir(f.get("kind"), mime), nsha, "jpg" if mime == "image/jpeg" else "webp"
                )
                await supa.put(bucket, npath, data, mime)
                await supa.ledger(db, bucket, npath, len(data), mime, nsha)
                old = f["storage_key"]
                upd.update(
                    {"storage_key": supa.key(bucket, npath), "sha256": nsha, "size": len(data), "content_type": mime}
                )
                await db.files.update_one({"id": fid}, {"$set": upd})
                if not await _still_used(old):
                    await supa.delete(bucket, [path])
                path = npath
            try:
                upd["variant_names"] = await make_variants(bucket, path, data)
                upd["variants_state"] = "ready"
            except Exception:
                log.exception("variants failed for %s", fid)
                upd["variants_state"] = "failed"
        await db.files.update_one({"id": fid}, {"$set": upd})
    except Exception:
        log.exception("after_confirm failed for %s", fid)


# ---- 24 h orphan clean-up (REQ-525) -------------------------------------------------------------------------------
async def cleanup_orphans(hours: float = 24) -> dict:
    cut = (datetime.now(UTC) - timedelta(hours=hours)).isoformat()
    removed = 0
    async for u in db.media_uploads.find(
        {"state": {"$in": ["signed", "rejected"]}, "created_at": {"$lt": cut}}, {"_id": 0}
    ):
        k = supa.key(u["bucket"], u["path"])
        if not await _still_used(k) and not await db.media_uploads.find_one(
            {"bucket": u["bucket"], "path": u["path"], "state": "confirmed"}, {"_id": 1}
        ):
            await supa.delete(u["bucket"], [u["path"]])
            removed += 1
        await db.media_uploads.update_one({"id": u["id"]}, {"$set": {"state": "expired", "cleaned_at": _now()}})
    return {"removed": removed}


# ---- sources of uploaded media (files pipeline + older upload routes) ---------------------------------------------
TOP = ("files", "documents", "cms_media", "construction_photos")


async def _items():
    """(collection, record id, field, array, storage key, mime, kind, company, created_at) for every uploaded file."""
    for c in TOP:
        async for d in db[c].find({"storage_key": {"$type": "string"}}, {"_id": 0}):
            yield (
                c,
                d["id"],
                "storage_key",
                None,
                d["storage_key"],
                d.get("content_type") or d.get("mime") or "",
                d.get("kind"),
                d.get("company_id"),
                d.get("created_at"),
            )
    async for p in db.projects.find(
        {"$or": [{"photos.storage_key": {"$type": "string"}}, {"cover_storage_key": {"$type": "string"}}]}, {"_id": 0}
    ):
        for ph in p.get("photos") or []:
            if ph.get("storage_key"):
                yield (
                    "projects",
                    p["id"],
                    "photos",
                    ph["id"],
                    ph["storage_key"],
                    ph.get("mime") or "image/jpeg",
                    None,
                    p.get("company_id"),
                    p.get("created_at"),
                )
        if p.get("cover_storage_key"):
            yield (
                "projects",
                p["id"],
                "cover_storage_key",
                None,
                p["cover_storage_key"],
                p.get("cover_mime") or "image/jpeg",
                None,
                p.get("company_id"),
                p.get("created_at"),
            )
    for c in await db.list_collection_names():
        if c in TOP or c == "projects":
            continue
        async for d in db[c].find(
            {"attachments.storage_key": {"$type": "string"}},
            {"_id": 0, "id": 1, "attachments": 1, "company_id": 1, "created_at": 1},
        ):
            for i, a in enumerate(d.get("attachments") or []):
                if a.get("storage_key"):
                    yield (
                        c,
                        d["id"],
                        "attachments",
                        i,
                        a["storage_key"],
                        a.get("mime") or "",
                        None,
                        d.get("company_id"),
                        d.get("created_at"),
                    )


async def _switch(c, rid, field, arr, new_key, old_key):
    if field == "photos":
        await db[c].update_one(
            {"id": rid},
            {"$set": {"photos.$[p].storage_key": new_key, "photos.$[p].legacy_storage_key": old_key}},
            array_filters=[{"p.id": arr}],
        )
    elif field == "attachments":
        await db[c].update_one(
            {"id": rid, f"attachments.{arr}.storage_key": old_key},
            {"$set": {f"attachments.{arr}.storage_key": new_key, f"attachments.{arr}.legacy_storage_key": old_key}},
        )
    elif field == "cover_storage_key":
        await db[c].update_one(
            {"id": rid}, {"$set": {"cover_storage_key": new_key, "legacy_cover_storage_key": old_key}}
        )
    else:
        await db[c].update_one(
            {"id": rid}, {"$set": {"storage_key": new_key, "legacy_storage_key": old_key, "media_verified_at": _now()}}
        )


def _skip(k: str) -> bool:
    p = k.split("/", 1)[1] if k.startswith(storage.APP_NAME + "/") else k
    return k.startswith(supa.PREFIX) or p.startswith(storage.STAY)


async def migrate(limit: int | None = None) -> dict:
    """REQ-522: copy each Emergent picture / document to Supabase, verify sha256 by reading it back, switch the record.
    Idempotent (content-hash path, upsert) and resumable (switched records are skipped). Report in settings."""
    rep = {
        "state": "running",
        "started_at": _now(),
        "copied": 0,
        "bytes": 0,
        "verified": 0,
        "already": 0,
        "failed": [],
        "by_collection": {},
    }
    await db.settings.update_one({"key": "media_migration"}, {"$set": {"value": rep}}, upsert=True)
    done = 0
    async for c, rid, field, arr, k, mime, kind, company, created in _items():
        bc = rep["by_collection"].setdefault(c, {"items": 0, "copied": 0, "bytes": 0, "already": 0})
        bc["items"] += 1
        if k.startswith(supa.PREFIX):
            bc["already"] += 1
            rep["already"] += 1
            continue
        if _skip(k):
            continue
        if limit is not None and done >= limit:
            break
        try:
            data, ctype = await storage.get_object(k)
            mime = mime or ctype or "application/octet-stream"
            sha = hashlib.sha256(data).hexdigest()
            bucket = supa.bucket_for(kind, mime)
            when = datetime.fromisoformat(created) if isinstance(created, str) else None
            ext = k.rsplit(".", 1)[-1] if "." in k.rsplit("/", 1)[-1] else "bin"
            path = await supa.find_same(db, company, bucket, sha) or supa.object_path(
                company, supa.kind_dir(kind, mime), sha, ext[:5], when
            )
            await supa.put(bucket, path, data, mime)
            got, n = await supa.sha256_of(bucket, path)
            if got != sha or n != len(data):
                raise RuntimeError("checksum mismatch after copy")
            await supa.ledger(db, bucket, path, len(data), mime, sha, "migration")
            new_key = supa.key(bucket, path)
            if mime in IMG:
                if c == "files":
                    names = await make_variants(bucket, path, data)
                    await db.files.update_one(
                        {"id": rid},
                        {"$set": {"variant_names": names, "variants_state": "ready", "hash_state": "verified"}},
                    )
                else:
                    from services.thumbs import ensure_thumb

                    await ensure_thumb(new_key, data)
            await _switch(c, rid, field, arr, new_key, k)
            bc["copied"] += 1
            bc["bytes"] += len(data)
            rep["copied"] += 1
            rep["verified"] += 1
            rep["bytes"] += len(data)
            done += 1
        except Exception as e:  # noqa: BLE001 — listed once per run; the record keeps reading its Emergent copy
            gone = getattr(getattr(e, "response", None), "status_code", None) == 404
            log.warning("migration %s/%s failed: %s", c, rid, "missing source" if gone else e)
            rep["failed"].append({"collection": c, "id": rid, "why": "missing source" if gone else str(e)[:160]})
            rep["missing_source"] = rep.get("missing_source", 0) + gone
        if done % 25 == 0:
            await db.settings.update_one({"key": "media_migration"}, {"$set": {"value": rep}})
    rep["missing"] = len(rep["failed"])
    rep["state"] = "done"
    rep["finished_at"] = _now()
    await db.settings.update_one({"key": "media_migration"}, {"$set": {"value": rep}}, upsert=True)
    return rep


# ---- nightly integrity (REQ-523, Q-85) ----------------------------------------------------------------------------
async def integrity_check() -> dict:
    sem = asyncio.Semaphore(8)
    missing, checked = [], 0

    async def one(c, rid, k):
        nonlocal checked
        async with sem:
            b, p = supa.split(k)
            if await supa.head(b, p) is None:
                missing.append({"collection": c, "id": rid, "object": k})
            checked += 1

    jobs = []
    async for c, rid, _f, _a, k, _m, _k, _co, _cr in _items():
        if k.startswith(supa.PREFIX):
            jobs.append(one(c, rid, k))
    async for f in db.files.find(
        {"storage_key": {"$regex": "^sb:"}, "is_active": True},
        {"_id": 0, "id": 1, "variant_names": 1, "variants_state": 1, "is_image": 1, "hash_state": 1},
    ):
        for v in (f.get("variant_names") or {}).values():
            if str(v).startswith(supa.PREFIX):
                jobs.append(one("files.variants", f["id"], v))
        if f.get("is_image") and f.get("variants_state") != "ready":
            missing.append(
                {"collection": "files.variants", "id": f["id"], "object": f"variants {f.get('variants_state')}"}
            )
    await asyncio.gather(*jobs)
    out = {"at": _now(), "checked": checked, "missing_count": len(missing), "missing": missing[:50]}
    await db.settings.update_one({"key": "media_integrity_last"}, {"$set": {"value": out}}, upsert=True)
    return out


async def nightly_loop():
    """Leader-only: orphan clean-up + integrity check once a day (first run 10 min after start)."""
    await asyncio.sleep(600)
    while True:
        if supa.active():
            try:
                await cleanup_orphans()
                await integrity_check()
            except Exception:
                log.exception("media nightly failed")
        await asyncio.sleep(24 * 3600)


_jobs: dict = {}


def start_migration() -> bool:
    t = _jobs.get("migrate")
    if t and not t.done():
        return False
    _jobs["migrate"] = asyncio.create_task(migrate())
    return True


async def smoke_gate() -> str | None:
    """A real project stays off (no buckets, no routing, no migration) until tools/supa_real_smoke.py passed for this URL."""
    if not supa.is_real():
        return None
    from urllib.parse import urlparse

    ok = ((await db.settings.find_one({"key": "supabase_smoke"}, {"_id": 0, "value": 1})) or {}).get("value") or {}
    host = urlparse(supa._cfg()[0]).hostname
    if ok.get("ok") and ok.get("host") == host:
        return None
    return "waiting for the real smoke (python -m tools.supa_real_smoke)"


async def switch_on() -> dict:
    """Keys present (start-up or by hand): create / verify the private buckets; only then do new uploads route to
    Supabase; then start (or resume) the one-time migration in the background unless it already finished clean."""
    if not supa.active():
        return {"switched_on": False, "why": "keys not set"}
    if why := await smoke_gate():
        return {"switched_on": False, "why": why}
    buckets = await supa.ensure_buckets()
    if not supa.routing_on():
        return {"switched_on": False, "why": "bucket check failed", "buckets": buckets}
    rep = ((await db.settings.find_one({"key": "media_migration"}, {"_id": 0, "value": 1})) or {}).get("value") or {}
    started = False
    if not (rep.get("state") == "done" and not rep.get("missing")):
        started = start_migration()
    return {"switched_on": True, "buckets": buckets, "migration_started": started}


def tone(used: int, plan: int) -> str:
    """Amber from 70 % of the plan, red from 90 % (Pro 100 GB → 70 / 90 GB). Display only: nothing blocks on it."""
    pct = used * 100 / plan
    return "red" if pct >= 90 else "amber" if pct >= 70 else "ok"


# ---- System Health (REQ-523) --------------------------------------------------------------------------------------
async def status() -> dict:
    if not supa.active():
        return {
            "configured": False,
            "connected": False,
            "message": "not connected — add keys to switch on",
            "media_folder": supa.env_name(),
        }
    out = {
        "configured": True,
        "routing": supa.routing_on(),
        "real": supa.is_real(),
        "plan_bytes": supa.plan_bytes(),
        "media_folder": supa.env_name(),
    }
    try:
        out["ping_ms"] = await asyncio.wait_for(supa.ping(), 4)
        out["connected"] = True
    except Exception as e:  # noqa: BLE001
        out.update({"connected": False, "message": "Storage unavailable — " + type(e).__name__})
    rows = await db.storage_ledger.aggregate(
        [
            {"$match": {"provider": "supabase", "real": supa.is_real()}},
            {"$group": {"_id": {"b": "$bucket", "p": "$purpose"}, "bytes": {"$sum": "$bytes"}, "objects": {"$sum": 1}}},
        ]
    ).to_list(None)
    out["by_bucket"] = sorted(
        ({"bucket": r["_id"]["b"], "kind": r["_id"]["p"], "bytes": r["bytes"], "objects": r["objects"]} for r in rows),
        key=lambda r: -r["bytes"],
    )
    used = sum(r["bytes"] for r in out["by_bucket"])
    pct = round(used * 100 / out["plan_bytes"], 1)
    out.update({"used_bytes": used, "percent": pct, "tone": tone(used, out["plan_bytes"])})
    for k, s in (("integrity", "media_integrity_last"), ("migration", "media_migration")):
        out[k] = ((await db.settings.find_one({"key": s}, {"_id": 0, "value": 1})) or {}).get("value")
    if out["integrity"]:
        out["integrity"] = {k: out["integrity"].get(k) for k in ("at", "checked", "missing_count")}
    if out["migration"]:
        out["migration"] = {
            k: out["migration"].get(k) for k in ("state", "copied", "bytes", "verified", "missing", "finished_at")
        }
    return out
