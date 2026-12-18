"""3V-B REQ-722…724 / Q-121 / Q-126: "Test storage" — per bucket, in parallel: write a 64-byte probe under
{env}/_healthcheck/, read it back, compare SHA-256, make a signed link, delete it. Plain words per failing step; the
probe is always removed (finally); nothing stays in the storage ledger, so no usage figure moves."""

import asyncio
import hashlib
import os
import time
import uuid

import storage
import supa
from db import db

PLAIN = {
    "write": "could not write",
    "read": "could not read back — storage may be down",
    "hash": "file came back different",
    "sign": "could not make a link",
    "delete": "could not remove the test file",
}
PNG = b"\x89PNG\r\n\x1a\n"
MIME = {"kkt-media": "image/png", "kkt-kyc": "image/png", "kkt-docs": "text/plain"}
APP = "app storage"


class _Step(Exception):
    pass


async def _supabase(bucket: str, env: str) -> dict:
    mime = MIME.get(bucket, "text/plain")
    path = f"{env}/_healthcheck/{uuid.uuid4().hex}.{'png' if mime == 'image/png' else 'txt'}"
    data = PNG + os.urandom(56)
    return await _round(
        bucket,
        lambda: supa.put(bucket, path, data, mime),
        lambda: supa.get(bucket, path),
        lambda: supa.sign_view(bucket, path, 60),
        lambda: supa.delete(bucket, [path]),
        data,
    )


async def _emergent(env: str) -> dict:
    path = f"{storage.APP_NAME}/backups/_healthcheck/{env}/{uuid.uuid4().hex}.txt"  # STAY path: always Emergent
    data = os.urandom(64)

    async def put():
        await asyncio.to_thread(storage._put, path, data, "text/plain")
        await db.storage_ledger.delete_many({"path": path})  # the probe never counts as usage

    async def sign():
        from services import signing

        return signing.sign(path, int(time.time()) + 60)  # the app's own signed link (Emergent has none of its own)

    return await _round(
        APP,
        put,
        lambda: asyncio.to_thread(storage._get, path),
        sign,
        lambda: asyncio.to_thread(storage._delete, path),
        data,
    )


async def _round(name, put, get, sign, delete, data) -> dict:
    t0, step, written, fail = time.perf_counter(), "write", False, None
    try:
        await put()
        written, step = True, "read"
        got, signed = await asyncio.gather(get(), sign(), return_exceptions=True)  # Q-126: read ∥ sign
        if isinstance(got, BaseException):
            raise got
        step = "hash"
        body = got[0] if isinstance(got, tuple) else got
        if hashlib.sha256(body).hexdigest() != hashlib.sha256(data).hexdigest():
            raise _Step
        step = "sign"
        if isinstance(signed, BaseException) or not signed:
            raise _Step
    except Exception:  # noqa: BLE001 — the step decides the plain words
        fail = step
    finally:
        if written:
            try:
                await delete()
            except Exception:  # noqa: BLE001
                fail = fail or "delete"
    ms = round((time.perf_counter() - t0) * 1000)
    out = {"bucket": name, "ok": fail is None, "ms": ms, "step": fail}
    if fail:
        out["message"] = f"{name}: {PLAIN[fail]}"
    return out


async def run() -> dict:
    env = supa.env_name() or "unknown"
    t0 = time.perf_counter()
    jobs = [_emergent(env)]
    if await __import__("services.media", fromlist=["x"]).ensure_routing():
        jobs += [_supabase(b, env) for b in supa.buckets()]
    rows = list(await asyncio.gather(*jobs))
    ms = round((time.perf_counter() - t0) * 1000)
    ok = all(r["ok"] for r in rows)
    ticks = " ".join(f"{r['bucket']} {'✓' if r['ok'] else '✗'}" for r in rows)
    head = "Storage OK" if ok else "; ".join(r["message"] for r in rows if not r["ok"])
    out = {"ok": ok, "folder": env, "ms": ms, "buckets": rows, "summary": f"{head} · folder {env} · {ticks} · {ms} ms"}
    await db.settings.update_one({"key": "storage_test_last"}, {"$set": {"value": out | {"at": _now()}}}, upsert=True)
    return out


def _now() -> str:
    from datetime import UTC, datetime

    return datetime.now(UTC).isoformat()


# ---- root follow-up: "Files pointing to the other environment: N" ------------------------------------------------
FIELDS = {
    "files": ("storage_key", "legacy_storage_key"),
    "construction_photos": ("storage_key",),
    "projects": ("cover_storage_key",),
    "documents": ("storage_key",),
}


async def cross_env(limit: int = 50) -> dict:
    """Records whose Supabase key sits under the other environment's folder (live should show 0), plus reads of such
    keys this process served (supa.CROSS_READS)."""
    env = supa.env_name()
    other = "preview" if env == "prod" else "prod"
    rows, n = [], 0
    for coll, fields in FIELDS.items():
        for f in fields:
            q = {f: {"$regex": f"^{supa.PREFIX}[^/]+/{other}/"}}
            n += await db[coll].count_documents(q)
            async for d in db[coll].find(q, {"_id": 0, "id": 1, f: 1}).limit(max(0, limit - len(rows))):
                rows.append({"collection": coll, "id": d.get("id"), "key": d.get(f)})
    return {"count": n, "other": other, "items": rows, "reads": dict(list(supa.CROSS_READS.items())[:limit])}
