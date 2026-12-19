import asyncio
import contextlib
import contextvars
import hashlib
import logging
import os
import time
from datetime import UTC, datetime

import requests

logger = logging.getLogger("kkt.storage")
STORAGE_BASE = (os.environ.get("INTEGRATION_PROXY_URL") or "").strip() or "https://integrations.emergentagent.com"
REAL_URL = STORAGE_BASE.rstrip("/") + "/objstore/api/v1/storage"
# 3S REQ-467: tests / QA tools point this at the local fake storage server (tests/fake_storage.py)
STORAGE_URL = (os.environ.get("KKT_STORAGE_URL") or "").strip() or REAL_URL
QUOTA_BYTES = 5 * 1024**3  # 3S: Emergent File & media storage — 5 GB per organisation, objects can't be deleted
OPTIONAL = {"backup", "generated"}  # stopped first at ≥ 95 % (REQ-466)
EMERGENT_KEY = os.environ.get("EMERGENT_LLM_KEY")
APP_NAME = "kkt-erp"
_state = {"key": None}


class StorageFull(RuntimeError):
    """3S REQ-466: an optional write refused because File & media storage is ≥ 95 % used."""


def is_real() -> bool:
    return STORAGE_URL == REAL_URL


def _guard(size: int):
    """3S REQ-467: with KKT_STORAGE_GUARD=1 (the test suite / QA tools) nothing reaches the real storage — except one
    ≤ 1 KB smoke check when KKT_STORAGE_SMOKE=1 is set explicitly."""
    if is_real() and os.environ.get("KKT_STORAGE_GUARD") == "1":
        if not (os.environ.get("KKT_STORAGE_SMOKE") == "1" and size <= 1024):
            raise RuntimeError("REAL_STORAGE_FORBIDDEN: tests and QA tools must use the fake storage server")


def purpose_of(path: str) -> str:
    p = path.split("/", 1)[1] if path.startswith(APP_NAME + "/") else path
    for prefix, purpose in (
        ("backups/", "backup"),
        ("uploads/", "upload-part"),  # resumable parts (deleted after complete): never a dedupe target
        ("files/", "upload"),
        ("variants/", "photo"),
        ("kyc/", "kyc"),
        ("documents/", "document"),
        ("docs/", "generated"),
        ("generated/", "generated"),
        ("photos/", "photo"),
        ("visits/", "photo"),
        ("support/", "upload"),
        ("cms/", "document"),
        ("projects/", "document"),
        ("project-photos/", "photo"),
        ("construction/", "photo"),
        ("exports/", "generated"),
        ("brochures/", "generated"),
    ):
        if p.startswith(prefix):
            return purpose
    return "document"


_sync = {"db": None, "usage": (0.0, 0)}
WHO = contextvars.ContextVar("storage_who", default=None)  # set per request by deps.get_current_user (ledger "by")


def _db():
    if _sync["db"] is None:
        from pymongo import MongoClient

        _sync["db"] = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    return _sync["db"]


def usage_bytes(fresh: bool = False) -> int:
    """Real bytes written (storage ledger) + the one-time "before 3S" estimate; cached 30 s."""
    at, val = _sync["usage"]
    if fresh or time.monotonic() - at > 30:
        d = _db()
        got = list(
            d.storage_ledger.aggregate(
                [
                    {"$match": {"real": True, "provider": {"$ne": "supabase"}}},
                    {"$group": {"_id": None, "b": {"$sum": "$bytes"}}},
                ]
            )
        )
        base = (d.settings.find_one({"key": "storage_before_3s"}) or {}).get("value") or {}
        val = (got[0]["b"] if got else 0) + int(base.get("bytes") or 0)
        _sync["usage"] = (time.monotonic(), val)
    return val


def _check_quota(path: str, size: int):
    purpose = purpose_of(path)
    if is_real() and purpose in OPTIONAL and usage_bytes() + size >= 0.95 * QUOTA_BYTES:
        raise StorageFull(f"File storage is 95 % full — {purpose} copies are paused; uploads still work")


def _ledger(path: str, size: int, content_type: str, sha256: str | None):
    """3S REQ-464: every object written is recorded (best effort — a ledger hiccup never fails the upload)."""
    if "PYTEST_CURRENT_TEST" in os.environ:  # a test calling storage directly: no ledger in whatever DB the runner has
        return
    try:
        _db().storage_ledger.insert_one(
            {
                "path": path,
                "bytes": int(size),
                "purpose": purpose_of(path),
                "content_type": content_type,
                "sha256": sha256,
                "real": is_real(),
                "store": "real" if is_real() else "test",  # fake-server writes are the suite's / QA tools' own
                "by": WHO.get() or "system",
                "created_at": datetime.now(UTC).isoformat(),
            }
        )
        at, val = _sync["usage"]
        _sync["usage"] = (at, val + (int(size) if is_real() else 0))
    except Exception:  # noqa: BLE001
        logger.exception("storage ledger write failed for %s", path)


def find_by_hash(sha256: str) -> str | None:
    """3S REQ-469: an object with the same content already stored → its path (stored once, linked again)."""
    r = _db().storage_ledger.find_one(
        {
            "sha256": sha256,
            "real": is_real(),
            "provider": {"$ne": "supabase"},
            "purpose": {"$in": ["upload", "kyc", "document", "photo"]},
        },
        {"path": 1},
    )
    return r["path"] if r else None


def init_storage(force: bool = False):
    if _state["key"] and not force:
        return _state["key"]
    _guard(0)
    resp = requests.post(f"{STORAGE_URL}/init", json={"emergent_key": EMERGENT_KEY}, timeout=30)
    resp.raise_for_status()
    _state["key"] = resp.json()["storage_key"]
    return _state["key"]


REQUEST_BUDGET_S = float(os.environ.get("REQUEST_TIMEOUT_S") or "60")
SMALL_PUT = 16 * 1024 * 1024


def _put(path: str, data: bytes, content_type: str) -> dict:
    """Timeout scales with payload (200 MB under load needs > 120 s); transient 5xx / timeouts retried 3× with backoff.
    3I: a request-sized payload (≤ 16 MB) shares one deadline inside the request budget, so a hung storage connection
    is retried within the request instead of the request being cut at 60 s with no retry. Each attempt gets an equal
    slot of what is left for connect AND read: the gateway can take > 5 s to accept a connection after a large upload."""
    _guard(len(data))
    _check_quota(path, len(data))
    key = init_storage()
    per = 120 + len(data) // (1024 * 1024)
    end = time.monotonic() + REQUEST_BUDGET_S - 8 if len(data) <= SMALL_PUT else None
    last = None
    for attempt in range(3):
        if end is not None:
            left = end - time.monotonic()
            if left < 3:
                break
            timeout = min(per, left / (3 - attempt))
        else:
            timeout = per
        try:
            resp = requests.put(
                f"{STORAGE_URL}/objects/{path}",
                headers={"X-Storage-Key": key, "Content-Type": content_type},
                data=data,
                timeout=timeout,
            )
            if resp.status_code == 404:
                key = init_storage(force=True)
                resp = requests.put(
                    f"{STORAGE_URL}/objects/{path}",
                    headers={"X-Storage-Key": key, "Content-Type": content_type},
                    data=data,
                    timeout=timeout,
                )
            if resp.status_code >= 500:
                raise requests.HTTPError(f"storage {resp.status_code}", response=resp)
            resp.raise_for_status()
            _ledger(path, len(data), content_type, hashlib.sha256(data).hexdigest())
            return resp.json()
        except (requests.HTTPError, requests.ConnectionError, requests.Timeout) as e:
            if isinstance(e, requests.HTTPError) and e.response is not None and e.response.status_code < 500:
                raise
            last = e
            logger.warning("storage put transient (attempt %d): %s", attempt + 1, e)
            if attempt < 2:
                time.sleep(1.5 * (attempt + 1))
    raise last


def _transient(fn, what: str):
    """Gateway 5xx / connection reset / timeout under load are retried 3× with backoff (4xx are real answers)."""
    last = None
    for attempt in range(3):
        try:
            resp = fn()
            if resp.status_code >= 500:
                raise requests.HTTPError(f"storage {resp.status_code}", response=resp)
            return resp
        except (requests.HTTPError, requests.ConnectionError, requests.Timeout) as e:
            last = e
            logger.warning("storage %s transient (attempt %d): %s", what, attempt + 1, e)
            time.sleep(1.5 * (attempt + 1))
    raise last


def _get(path: str) -> tuple[bytes, str]:
    def go():
        resp = requests.get(f"{STORAGE_URL}/objects/{path}", headers={"X-Storage-Key": init_storage()}, timeout=60)
        if resp.status_code == 404:
            init_storage(force=True)
            resp = requests.get(f"{STORAGE_URL}/objects/{path}", headers={"X-Storage-Key": _state["key"]}, timeout=60)
        return resp

    resp = _transient(go, "get")
    resp.raise_for_status()
    return resp.content, resp.headers.get("Content-Type", "application/octet-stream")


# ---- 3SB: provider routing — uploaded pictures / documents → Supabase; backups, generated copies, parts → Emergent ----
STAY = ("backups/", "uploads/", "docs/", "generated/", "exports/", "brochures/", "thumbs/", "medium/", "variants/")


def provider_for(path: str) -> str:
    import supa

    if path.startswith(supa.PREFIX):
        return "supabase"
    p = path.split("/", 1)[1] if path.startswith(APP_NAME + "/") else path
    return "supabase" if supa.routing_on() and not p.startswith(STAY) else "emergent"


async def put_object(path: str, data: bytes, content_type: str) -> dict:
    if provider_for(path) == "emergent":
        return await asyncio.to_thread(_put, path, data, content_type)
    import supa
    from db import db

    if path.startswith(supa.PREFIX):
        bucket, obj = supa.split(path)
        sha = hashlib.sha256(data).hexdigest()
    else:
        kind = "kyc" if purpose_of(path) == "kyc" else None
        bucket = supa.bucket_for(kind, content_type)
        sha = hashlib.sha256(data).hexdigest()
        ext = path.rsplit(".", 1)[-1] if "." in path.rsplit("/", 1)[-1] else "bin"
        obj = await supa.find_same(db, supa.COMPANY.get(), bucket, sha)  # REQ-520: stored once, linked again
        if obj:
            return {"path": supa.key(bucket, obj), "size": len(data), "deduped": True}
        obj = supa.object_path(supa.COMPANY.get(), supa.kind_dir(kind, content_type), sha, ext)
    await supa.put(bucket, obj, data, content_type)
    await supa.ledger(db, bucket, obj, len(data), content_type, sha, WHO.get())
    return {"path": supa.key(bucket, obj), "size": len(data)}


async def get_object(path: str) -> tuple[bytes, str]:
    import supa

    if path.startswith(supa.PREFIX):
        return await supa.get(*supa.split(path))
    return await asyncio.to_thread(_get, path)


async def init_storage_async():
    try:
        await asyncio.to_thread(init_storage)
        logger.info("Object storage initialized")
    except Exception as e:
        logging.getLogger(__name__).debug("handled error", exc_info=True)
        logger.error("Object storage init failed: %s", e)


# ---- Phase J4: streaming primitives (no whole-file buffering) ----------------------------------------------------
def _put_stream(path: str, fileobj, content_type: str, size: int, sha256: str | None = None) -> dict:
    _guard(size)
    _check_quota(path, size)
    headers = {"Content-Type": content_type, "Content-Length": str(size)}

    def go():
        fileobj.seek(0)  # every attempt re-sends the whole spool
        resp = requests.put(
            f"{STORAGE_URL}/objects/{path}",
            headers={**headers, "X-Storage-Key": init_storage()},
            data=fileobj,
            timeout=900,
        )
        if resp.status_code == 404:
            fileobj.seek(0)
            init_storage(force=True)
            resp = requests.put(
                f"{STORAGE_URL}/objects/{path}",
                headers={**headers, "X-Storage-Key": _state["key"]},
                data=fileobj,
                timeout=900,
            )
        return resp

    resp = _transient(go, "put_stream")
    resp.raise_for_status()
    _ledger(path, size, content_type, sha256)
    return resp.json()


def _iter_stream(path: str, chunk: int = 1 << 20):
    resp = _transient(  # retried only while opening; once bytes flow a failure surfaces (no silent splice)
        lambda: requests.get(
            f"{STORAGE_URL}/objects/{path}", headers={"X-Storage-Key": init_storage()}, timeout=900, stream=True
        ),
        "iter",
    )
    with resp:
        resp.raise_for_status()
        yield from resp.iter_content(chunk)


async def put_stream(path: str, fileobj, content_type: str, size: int, sha256: str | None = None) -> dict:
    """Upload from an open file object (chunked transfer, memory O(chunk)). An `sb:` key goes to Supabase."""
    import supa

    if path.startswith(supa.PREFIX):
        from db import db

        bucket, obj = supa.split(path)
        await asyncio.to_thread(supa.put_file_sync, bucket, obj, fileobj, content_type, size)
        await supa.ledger(db, bucket, obj, size, content_type, sha256, WHO.get())
        return {"path": path, "size": size}
    return await asyncio.to_thread(_put_stream, path, fileobj, content_type, size, sha256)


def iter_object(path: str, chunk: int = 1 << 20):
    """Sync generator of bytes for StreamingResponse (run in threadpool by Starlette)."""
    import supa

    if path.startswith(supa.PREFIX):
        return supa.iter_sync(*supa.split(path), chunk)
    return _iter_stream(path, chunk)


class ObjectMissing(LookupError):
    """The stored object is gone (404 from the store) — found before any byte is sent."""


def open_object(path: str, chunk: int = 1 << 20):
    """iter_object, opened now: a missing object raises ObjectMissing here (a clean 404), not mid-response (a 500)."""
    import itertools

    import supa

    gen = iter_object(path, chunk)
    try:
        first = next(gen)
    except StopIteration:
        return iter(())
    except requests.HTTPError as e:
        if e.response is not None and e.response.status_code == 404:
            raise ObjectMissing(path) from e
        raise
    except supa.Rejected as e:
        if e.status in (400, 404):  # Supabase answers 400 "Object not found" for a missing object
            raise ObjectMissing(path) from e
        raise
    return itertools.chain([first], gen)


def _delete(path: str) -> int:
    resp = _transient(
        lambda: requests.delete(f"{STORAGE_URL}/objects/{path}", headers={"X-Storage-Key": init_storage()}, timeout=60),
        "delete",
    )
    if resp.status_code not in (
        200,
        204,
        404,
        405,
    ):  # 405: gateway without delete → parts are orphaned, listed by upload record for GC
        resp.raise_for_status()
    return resp.status_code


async def delete_object(path: str) -> int | None:
    import supa

    if path.startswith(supa.PREFIX):
        b, p = supa.split(path)
        return await supa.delete(b, [p])
    return await asyncio.to_thread(_delete, path)


# ---- 3V-D REQ-728: a stored file whose record could not be saved is removed again (no orphans) ------------------------
async def _test_fault() -> None:
    """Q-122 fault injection, test backends only: settings `test_fault_record_save` = N fails the next N record saves."""
    if os.environ.get("KKT_ROLE") != "test":
        return
    from db import db

    if await db.settings.find_one_and_update(
        {"key": "test_fault_record_save", "value": {"$gt": 0}}, {"$inc": {"value": -1}}
    ):
        raise RuntimeError("TEST_FAULT: record save failed")


async def discard(res: dict) -> None:
    """Remove a just-stored object and its ledger row — unless it was linked again (dedupe) or a record points at it."""
    import supa
    from db import db
    from services import media

    k = res.get("path") or ""
    if not k or res.get("deduped") or await media.in_use(k, but_upload=res.get("upload_id")):
        return
    try:
        if await delete_object(k) == 405:  # gateway without delete: the object stays, so does its usage row
            logger.warning("unsaved upload %s could not be deleted (gateway 405); listed by the nightly report", k)
            return
        if k.startswith(supa.PREFIX):
            b, p = supa.split(k)
            await db.storage_ledger.delete_many({"provider": "supabase", "bucket": b, "path": p})
        else:
            await db.storage_ledger.delete_many({"path": k, "provider": {"$ne": "supabase"}})
    except Exception:  # noqa: BLE001 — the original failure is what the user sees; the nightly report lists leftovers
        logger.exception("could not remove unsaved upload %s", k)


@contextlib.asynccontextmanager
async def kept_if_saved(*results: dict):
    """Wrap "save the record" after put_object: if the save fails, the stored file(s) go, then the error is raised."""
    try:
        await _test_fault()
        yield
    except BaseException:
        for r in results:
            await discard(r)
        raise
