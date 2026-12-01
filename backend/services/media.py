"""3SB: Supabase media pipeline jobs — post-confirm verification + picture variants, 24 h orphan clean-up, nightly
integrity check, one-time migration from Emergent storage, System Health status."""

import asyncio
import hashlib
import io
import logging
from datetime import UTC, datetime, timedelta

import storage
import supa
from core.company_scope import as_platform
from db import db
from services import heic, leader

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


HEIC_VARIANTS = {"thumb": 320, "display": heic.DISPLAY_PX}


async def heic_display(bucket: str, path: str) -> dict:
    """REQ-730: the HEIC original stays; a 1,600 px JPEG `display` variant is put beside it (once)."""
    if not heic.ready():
        return {"variants_state": "original_only"}
    from services.image_guard import DECODE

    data, _ = await supa.get(bucket, path)
    try:
        async with DECODE:
            out = {n: await asyncio.to_thread(heic.to_jpeg, data, px) for n, px in HEIC_VARIANTS.items()}
    except Exception:
        log.exception("HEIC display version failed for %s", path)
        return {"variants_state": "failed"}
    names = {}
    for n, jpg in out.items():
        vp = f"{path.rsplit('.', 1)[0]}.{n}.jpg"
        await supa.put(bucket, vp, jpg, "image/jpeg")
        await supa.ledger(db, bucket, vp, len(jpg), "image/jpeg", hashlib.sha256(jpg).hexdigest())
        names[n] = supa.key(bucket, vp)
    return {"variant_names": names, "variants_state": "ready"}


def variant_path(path: str, name: str) -> str:
    return f"{path.rsplit('.', 1)[0]}.{name}.webp"


async def make_variants(bucket: str, path: str, data: bytes) -> dict[str, str]:
    """320 px thumb + 1,600 px display WebP, once, beside the original (KYC variants stay in kkt-kyc)."""
    names = {}
    from services.image_guard import DECODE

    async with DECODE:
        rendered = await asyncio.to_thread(_render, data)
    for name, blob in rendered.items():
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


@as_platform("storage: one bucket for every company")
async def in_use(k: str, *, but_file: str | None = None, but_upload: str | None = None) -> bool:
    """Does ANY record still point at this stored object? Content-hash paths are shared (dedupe, both companies' records,
    migration), so every collection that stores keys counts — files, documents, CMS, construction photos, project
    photos / covers, attachments, picture variants — plus uploads still in flight. Never delete when this is True."""
    for c in TOP:
        q = {"storage_key": k}
        if c == "files" and but_file:
            q["id"] = {"$ne": but_file}
        if await db[c].find_one(q, {"_id": 1}):
            return True
    if await db.projects.find_one({"$or": [{"photos.storage_key": k}, {"cover_storage_key": k}]}, {"_id": 1}):
        return True
    for c in await db.list_collection_names():
        if c not in TOP and c != "projects" and await db[c].find_one({"attachments.storage_key": k}, {"_id": 1}):
            return True
    if await db.service_requests.find_one({"thread.attachments.storage_key": k}, {"_id": 1}):
        return True
    vq = {
        "$expr": {
            "$in": [k, {"$map": {"input": {"$objectToArray": {"$ifNull": ["$variant_names", {}]}}, "in": "$$this.v"}}]
        }
    }
    if await db.files.find_one(vq, {"_id": 1}):
        return True
    b, path = supa.split(k)
    uq = {"bucket": b, "path": path, "state": {"$in": ["signed", "confirming", "confirmed"]}}
    if but_upload:
        uq["id"] = {"$ne": but_upload}
    return bool(await db.media_uploads.find_one(uq, {"_id": 1}))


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
            if not await in_use(f["storage_key"], but_file=fid):
                await supa.delete(bucket, [path])
            return
        upd = {"hash_state": "verified", "media_verified_at": _now()}
        if f.get("is_image") and f["content_type"] in IMG:
            data, _ = await supa.get(bucket, path)
            from services.image_guard import DECODE

            try:
                async with DECODE:
                    fit = await asyncio.to_thread(_fit, data, f["content_type"])
            except Exception:  # not decodable: kept as uploaded, variants below mark it failed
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
                if not await in_use(old):
                    await supa.delete(bucket, [path])
                path = npath
            try:
                upd["variant_names"] = await make_variants(bucket, path, data)
                upd["variants_state"] = "ready"
            except Exception:
                log.exception("variants failed for %s", fid)
                upd["variants_state"] = "failed"
        elif f["content_type"] == heic.HEIC:
            upd.update(await heic_display(bucket, path))
        await db.files.update_one({"id": fid}, {"$set": upd})
    except Exception:
        log.exception("after_confirm failed for %s", fid)


# ---- 24 h orphan clean-up (REQ-525) -------------------------------------------------------------------------------
@as_platform("storage: one bucket for every company")
async def cleanup_orphans(hours: float = 24) -> dict:
    cut = (datetime.now(UTC) - timedelta(hours=hours)).isoformat()
    removed = 0
    async for u in db.media_uploads.find(
        {"state": {"$in": ["signed", "rejected"]}, "created_at": {"$lt": cut}}, {"_id": 0}
    ):
        k = supa.key(u["bucket"], u["path"])
        # a deduped upload never owned its path; any other referrer (any collection, any company) keeps the object
        if not u.get("deduped") and not await in_use(k, but_upload=u["id"]):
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


@as_platform("storage: one bucket for every company")
async def migrate(limit: int | None = None) -> dict:
    """REQ-522: copy each Emergent picture / document to Supabase, verify sha256 by reading it back, switch the record.
    Idempotent (content-hash path, upsert) and resumable (switched records are skipped). Report in settings."""
    prev = await _report()
    resume = prev.get("state") == "running"  # the last holder stopped mid-way (restart / hot reload): carry on
    rep = {
        "state": "running",
        "started_at": prev.get("started_at") if resume else _now(),
        "copied": prev.get("copied", 0) if resume else 0,
        "bytes": prev.get("bytes", 0) if resume else 0,
        "verified": prev.get("verified", 0) if resume else 0,
        "already": 0,
        "failed": [],
        "by_collection": {},
        "resumed": prev.get("resumed", 0) + 1 if resume else 0,
        "runner": leader.ME,
    }
    carried = rep["copied"]  # records the earlier pass switched now read as "already": not counted twice
    lost = asyncio.Event()
    hb = asyncio.create_task(_heartbeat(lost))
    try:
        return await _migrate_items(rep, carried, limit, lost)
    finally:
        hb.cancel()


async def _migrate_items(rep: dict, carried: int, limit: int | None, lost: asyncio.Event) -> dict:
    if not await _write_report(rep):
        return rep
    done = 0
    async for c, rid, field, arr, k, mime, kind, company, created in _items():
        if lost.is_set():
            return rep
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
            if lost.is_set():
                return rep
            await _switch(c, rid, field, arr, new_key, k)
            bc["copied"] += 1
            bc["bytes"] += len(data)
            rep["copied"] += 1
            rep["verified"] += 1
            rep["bytes"] += len(data)
            done += 1
        except Exception as e:  # listed once per run; the record keeps reading its Emergent copy
            gone = getattr(getattr(e, "response", None), "status_code", None) == 404
            log.warning("migration %s/%s failed: %s", c, rid, "missing source" if gone else e)
            rep["failed"].append({"collection": c, "id": rid, "why": "missing source" if gone else str(e)[:160]})
            rep["missing_source"] = rep.get("missing_source", 0) + gone
        if lost.is_set():  # the heartbeat lost the lease: this pass stops before switching anything else
            return rep
        if done % 25 == 0:
            await _write_report(rep)
    rep["already"] = max(0, rep["already"] - carried)
    rep["missing"] = len(rep["failed"])
    rep["state"] = "done"
    rep["finished_at"] = _now()
    await _write_report(rep)
    return rep


MIG_LOCK = "media_migration"


async def _report() -> dict:
    return ((await db.settings.find_one({"key": "media_migration"}, {"_id": 0, "value": 1})) or {}).get("value") or {}


async def _write_report(rep: dict) -> bool:
    """Single writer: only the current lease holder updates the report; anyone else is refused."""
    if not await db.locks.find_one({"name": MIG_LOCK, "owner": leader.ME, "expires_at": {"$gt": datetime.now(UTC)}}):
        log.warning("media migration: report write refused (%s does not hold the lease)", leader.ME)
        return False
    await db.settings.update_one({"key": "media_migration"}, {"$set": {"value": rep}}, upsert=True)
    return True


async def _heartbeat(lost: asyncio.Event) -> None:
    """Renews the migration lease on time, not per item: one slow copy (a big file, a slow region) never lets it lapse."""
    while not lost.is_set():
        await asyncio.sleep(leader.RENEW / 2)
        if not (await leader.try_acquire(MIG_LOCK))[0]:
            log.warning("media migration: lease lost, stopping (the new holder resumes)")
            lost.set()


async def _migration_runner() -> dict | None:
    """One migration for every worker and replica (prod: 4 × 2): only the 'media_migration' lease holder runs it.
    The others wait; they stop when a pass finishes after they started. A holder that dies (hot reload) lets the
    lease lapse (TTL); the next holder resumes from the running report."""
    asked = _now()
    while True:
        rep = await _report()
        if rep.get("state") == "done" and (rep.get("finished_at") or "") >= asked:
            return None
        if (await leader.try_acquire(MIG_LOCK))[0]:
            try:
                return await migrate()
            finally:
                await db.locks.update_one(
                    {"name": MIG_LOCK, "owner": leader.ME}, {"$set": {"expires_at": datetime.now(UTC)}}
                )
        await asyncio.sleep(leader.RENEW)


# ---- 3V-D REQ-729: stored files that no record points at (read-only list; nothing is ever deleted) ---------------
SKIP_PURPOSE = ("backup", "upload-part", "generated")
DERIVED = ("variants/", "thumbs/", "medium/", "_healthcheck", "_backups/")


async def _pointers() -> set[str]:
    keys = {k async for _c, _r, _f, _a, k, _m, _k, _co, _cr in _items()}
    async for sr in db.service_requests.find({"thread.attachments.storage_key": {"$type": "string"}}, {"_id": 0}):
        keys |= {a["storage_key"] for m in sr.get("thread") or [] for a in m.get("attachments") or []}
    async for f in db.files.find({"variant_names": {"$ne": {}}}, {"_id": 0, "variant_names": 1}):
        keys |= {str(v) for v in (f.get("variant_names") or {}).values()}
    async for u in db.media_uploads.find({"state": {"$in": ["signed", "confirming"]}}, {"_id": 0}):
        keys.add(supa.key(u["bucket"], u["path"]))
    return keys


@as_platform("storage: one bucket for every company")
async def files_without_record() -> list[dict]:
    keys = await _pointers()
    out = []
    async for r in db.storage_ledger.find({"purpose": {"$nin": list(SKIP_PURPOSE)}}, {"_id": 0}):
        k = supa.key(r["bucket"], r["path"]) if r.get("provider") == "supabase" else r["path"]
        if k in keys or any(d in k for d in DERIVED) or ".thumb." in k or ".display." in k:
            continue
        out.append(
            {"object": k, "bytes": r.get("bytes"), "purpose": r.get("purpose"), "created_at": r.get("created_at")}
        )
    return out


# ---- nightly integrity (REQ-523, Q-85) ----------------------------------------------------------------------------
@as_platform("storage: one bucket for every company")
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
    stray = await files_without_record()
    out = {
        "at": _now(),
        "checked": checked,
        "missing_count": len(missing),
        "missing": missing[:50],
        "without_record_count": len(stray),
        "without_record": stray[:50],
    }
    await db.settings.update_one({"key": "media_integrity_last"}, {"$set": {"value": out}}, upsert=True)
    return out


async def nightly_loop():
    """Leader-only: orphan clean-up + integrity check once a day (first run 10 min after start)."""
    await asyncio.sleep(600)
    while True:
        if supa.active() or await ensure_routing():
            try:
                with __import__("core.company_scope", fromlist=["x"]).platform("storage: one bucket for every company"):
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
    _jobs["migrate"] = asyncio.create_task(_migration_runner())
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


async def _fresh_project_smoke() -> bool:
    """SEC-004: production gets its own (fresh) project, where nobody can run the CLI — the deployed leader runs the
    same ≤ 1 KB smoke itself for this URL before anything routes or migrates. Never under the test/QA guard."""
    import os
    from types import SimpleNamespace

    if os.environ.get("KKT_STORAGE_GUARD") == "1":
        return False
    from tools import supa_real_smoke

    log.info("[3SB] no smoke recorded for this project URL — running it now")
    return await supa_real_smoke.main(SimpleNamespace(switch_on=False))


async def switch_on() -> dict:
    out = await _switch_on()
    await supa.warm()  # Q-126: the pool is warm the moment routing comes on
    return out


async def _switch_on() -> dict:
    """Keys present (start-up or by hand): create / verify the private buckets; only then do new uploads route to
    Supabase; then start (or resume) the one-time migration in the background unless it already finished clean."""
    if not supa.active():
        return {"switched_on": False, "why": "keys not set"}
    if why := await smoke_gate():
        if not await _fresh_project_smoke():
            return {"switched_on": False, "why": why}
    buckets = await supa.ensure_buckets()
    if not supa.routing_on():
        return {"switched_on": False, "why": "bucket check failed", "buckets": buckets}
    rep = await _report()
    started = False
    if not (rep.get("state") == "done" and not rep.get("missing")):
        started = start_migration()
    return {"switched_on": True, "buckets": buckets, "migration_started": started}


_WAKE: dict = {"task": None}


async def ensure_routing(timeout: float = 8.0) -> bool:
    """3V-D r1: background jobs (nightly backup, integrity, Test storage) never wait for a staff request — they wake
    routing the same safe way (host proof, then the bucket check), bounded, one shared attempt per process."""
    if supa.routing_on():
        return True
    if not supa._wakeable() or __import__("services.first_launch", fromlist=["x"]).STATE["locked"]:
        return False

    async def wake():
        if await supa.self_verify():
            await switch_on()

    t = _WAKE["task"]
    if t is None or t.done():
        t = _WAKE["task"] = asyncio.create_task(wake())
    try:
        await asyncio.wait_for(asyncio.shield(t), timeout)
    except Exception:  # noqa: BLE001 — timeout / failure: the caller decides with routing still off
        log.info("[3SB] routing not ready within %.0f s", timeout)
    return supa.routing_on()


async def switch_on_until_ready(every: float = 60, tries: int | None = None) -> dict:
    """Start-up: a failed bucket check (first-boot race, a Supabase blip) is retried here — no restart needed. Stops on
    success or on a reason a retry cannot fix (no keys, smoke not passed)."""
    n, out = 0, {}
    while tries is None or n < tries:
        n += 1
        try:
            out = await switch_on()
            if out.get("switched_on") or out.get("why") not in ("bucket check failed",):
                return out
        except Exception as e:  # noqa: BLE001 — logged; the next round retries
            log.warning("[3SB] switch-on attempt %d failed: %s", n, e)
            out = {"switched_on": False, "why": str(e)[:160]}
        await asyncio.sleep(every)
    return out


def tone(used: int, plan: int) -> str:
    """Amber from 70 % of the plan, red from 90 % (Pro 100 GB → 70 / 90 GB). Display only: nothing blocks on it."""
    pct = used * 100 / plan
    return "red" if pct >= 90 else "amber" if pct >= 70 else "ok"


# ---- System Health (REQ-523) --------------------------------------------------------------------------------------
async def status() -> dict:
    return {**await _status(), "routing_via": supa.routing_how()}  # 3V-D r2: how routing came on / why it is off


@as_platform("storage: one bucket for every company")
async def _status() -> dict:
    if supa.dormant():
        return {
            "configured": False,
            "connected": False,
            "dormant": True,
            "tone": "amber",
            "message": "Supabase: waiting for the production project keys (Manage Publishes → Secrets)",
            "media_folder": supa.env_name(),
        }
    if (mm := supa.host_mismatch()) and not supa.dormant():
        return {
            "configured": False,
            "connected": False,
            "dormant": True,
            "tone": "red",
            "message": f"ERP_PUBLIC_URL ({mm[0] or 'empty'}) doesn't match this site ({mm[1]}): "
            "set it in Manage Publishes → Secrets",
            "media_folder": supa.env_name(),
        }
    url, key = supa._cfg()
    if url and key and not supa.dormant() and not supa.host_ok():
        return {
            "configured": False,
            "connected": False,
            "dormant": True,
            "tone": "amber",
            "message": f"Supabase: waiting for the first request on {supa.expected_host() or 'ERP_PUBLIC_URL'}",
            "media_folder": supa.env_name(),
        }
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
    if out["media_folder"] is None:  # not positively known: nothing routes to Supabase
        out.update({"connected": False, "tone": "red", "message": "media folder unknown — set ERP_PUBLIC_URL"})
        return out
    try:
        out["ping_ms"] = await asyncio.wait_for(supa.ping(), 4)
        out["connected"] = True
    except Exception as e:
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
    from services import storage_test

    out["storage_test"] = ((await db.settings.find_one({"key": "storage_test_last"}, {"_id": 0})) or {}).get("value")
    out["cross_env_count"] = (await storage_test.cross_env(limit=0))["count"]  # 3V-B: live should show 0
    return out
