"""3V-A REQ-735…741: nightly Python backup (no mongodump). One gzip stream of BSON frames {"c": collection, "d": doc},
a SHA-256 manifest with per-collection counts, two independent private copies:
  primary   — Emergent object storage, kkt-erp/backups/{env}/{date}/ (STAY path, never public);
  secondary — Supabase kkt-docs, {env}/_backups/{date}/{rid}/ in parts ≤ 45 MB (B4, services/backup_offsite.py)
              — only when Supabase routing is on; room is made by pruning the oldest verified copies first.
Each copy is read back and checked (SHA-256 + frame counts = manifest). The temp file lives in /tmp — never the app
folder or the DB (REQ-741). One run per IST night across all copies (locks row `backup:<date>`, REQ-740); a failed
night is retried 3× within the hour (REQ-737); the Emergent copy is pruned at 30 days (backup_runs, never a bucket walk), the Supabase copy only while a newer
verified copy exists (B4)."""

import asyncio
import gzip
import hashlib
import json
import logging
import os
import tempfile
import time
import uuid
from datetime import UTC, datetime, timedelta, timezone

import bson
from pymongo.errors import DuplicateKeyError

import storage
import supa
from db import db
from services import backup_offsite
from services.leader import ME

log = logging.getLogger("kkt.backup")
EXCLUDE = {"refresh_tokens", "idempotency_keys", "backups", "backup_files.files", "backup_files.chunks", "login_events"}
KEEP_DAYS = 30
RETRIES, RETRY_S = 3, 15 * 60
IST = timezone(timedelta(hours=5, minutes=30))
RUNNING: dict = {}  # run id → asyncio task (manual "Download backup now")
ACTIVE: set = set()  # B4-r1: every run this process is executing right now (nightly, manual, Back up now)


def _sha_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def frame_counts(path: str) -> dict:
    """Read a .bson.gz back: frames per collection."""
    out: dict = {}
    with gzip.open(path, "rb") as gz:
        for fr in bson.decode_file_iter(gz):
            out[fr["c"]] = out.get(fr["c"], 0) + 1
    return out


def tmp_dir() -> str:
    """REQ-741: never the app folder."""
    t = tempfile.gettempdir()
    return "/tmp" if os.path.abspath(t).startswith("/app") else t


def dump(d, progress=None) -> dict:
    """Sync (run in a thread) with a pymongo db. → {path, counts, db_counts, sha256, size}."""
    fd, path = tempfile.mkstemp(prefix="kkt-backup-", suffix=".bson.gz", dir=tmp_dir())
    counts, db_counts = {}, {}
    pause = float(os.environ.get("BACKUP_DUMP_PAUSE_MS") or 10) / 1000
    names = [c for c in sorted(d.list_collection_names()) if c not in EXCLUDE and not c.startswith("system.")]
    with os.fdopen(fd, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", compresslevel=6, mtime=0) as gz:
        for i, c in enumerate(names):
            if progress:
                progress("Reading the database", i / len(names))
            db_counts[c] = d[c].count_documents({})  # taken just before this collection's stream
            n = 0
            for doc in d[c].find({}, batch_size=500):
                gz.write(bson.encode({"c": c, "d": doc}))
                n += 1
                if pause and not n % 500:  # B4 Q-185: let the app's own reads through between batches
                    time.sleep(pause)
            counts[c] = n
    return {
        "path": path,
        "counts": counts,
        "db_counts": db_counts,
        "sha256": _sha_file(path),
        "size": os.path.getsize(path),
    }


STAGES = {"Reading the database": (0, 45), "Copy 1 · app storage": (45, 60), "Supabase copy": (60, 90)}
STAGES["Checking the Supabase copy"] = (90, 99)


def progress_for(rid: str):
    """B4 REQ-981: progress on the run row (sync pymongo, callable from the dump thread), at most every 0.5 s."""
    import time

    last = {"t": 0.0}

    def tick(stage: str, frac: float):
        lo, hi = STAGES.get(stage, (0, 99))
        if time.monotonic() - last["t"] < 0.5 and frac < 1:
            return
        last["t"] = time.monotonic()
        pct = round(lo + (hi - lo) * min(max(frac, 0), 1))
        storage._db().backup_runs.update_one({"id": rid}, {"$set": {"progress": {"stage": stage, "pct": pct}}})

    return tick


def _send(put, *args):
    """Sync upload of the temp archive: put(path, f, ctype, size[, sha]) for storage, put(bucket, path, f, ...) for supa."""
    *head, d = args
    with open(d["path"], "rb") as f:
        if put is storage._put_stream:
            return put(*head, f, "application/gzip", d["size"], d["sha256"])
        return put(*head, f, "application/gzip", d["size"])


def _check_copy(tmp_dir: str, chunks, want_sha: str, want_counts: dict) -> str | None:
    """Stream a stored copy back to a temp file and check it. → None when verified, else the reason."""
    fd, back = tempfile.mkstemp(prefix="kkt-backup-check-", dir=tmp_dir)
    try:
        with os.fdopen(fd, "wb") as f:
            for b in chunks:
                f.write(b)
        if _sha_file(back) != want_sha:
            return "read-back SHA-256 differs"
        got = backup_offsite.child("count", back)  # B4 Q-185: counted in a child process (same counts)
        bad = sorted(c for c in set(got) | set(want_counts) if got.get(c, 0) != want_counts.get(c, 0))
        return f"read-back counts differ: {', '.join(bad[:5])}" if bad else None
    finally:
        os.unlink(back)


async def run(why: str, by: dict | None = None, rid: str | None = None) -> dict:
    from services import job_runs

    rid = rid or uuid.uuid4().hex[:12]
    now = datetime.now(UTC)
    date = now.astimezone(IST).strftime("%Y-%m-%d")
    env = supa.env_name() or "unknown"
    doc = {"id": rid, "at": now.isoformat(), "date": date, "env": env, "why": why, "by": (by or {}).get("email")}
    doc |= {"state": "running", "verified": False, "pruned": False, "holder": ME, "beat_at": now.isoformat()}
    await db.backup_runs.update_one({"id": rid}, {"$set": doc}, upsert=True)
    job = await job_runs.start("BACKUP_PY", {"why": why})
    d, reason = None, None
    beat = asyncio.create_task(_beat(rid))
    ACTIVE.add(rid)
    try:
        tick = progress_for(rid)
        d = await asyncio.to_thread(backup_offsite.child, "dump", rid)  # B4 Q-185: same bytes, own process
        tick("Copy 1 · app storage", 0.0)
        manifest = {k: d[k] for k in ("counts", "db_counts", "sha256", "size")}
        manifest |= {"id": rid, "db": os.environ["DB_NAME"], "env": env, "app_sha": os.environ.get("KKT_BUILD_SHA")}
        manifest |= {"at": doc["at"], "total": sum(d["counts"].values()), "format": "gzip of BSON {c, d} frames"}
        drift = {c: [n, d["counts"].get(c)] for c, n in d["db_counts"].items() if n != d["counts"].get(c)}
        base = f"{storage.APP_NAME}/backups/{env}/{date}/{rid}"
        prim = {"path": f"{base}.bson.gz", "manifest": f"{base}.manifest.json", "verified": False, "reason": None}
        try:
            await asyncio.to_thread(_send, storage._put_stream, prim["path"], d)
            await storage.put_object(prim["manifest"], json.dumps(manifest, indent=1).encode(), "application/json")
            prim["reason"] = await asyncio.to_thread(
                _check_copy, tmp_dir(), storage.iter_object(prim["path"]), d["sha256"], d["counts"]
            )
        except Exception as e:  # noqa: BLE001
            prim["reason"] = f"primary copy failed: {type(e).__name__}: {str(e)[:120]}"
        prim["verified"] = prim["reason"] is None
        prim["state"] = "ok" if prim["verified"] else "failed"
        sec = await backup_offsite.copy(d, manifest, env, date, rid, tick)  # B4: parts, verified, own env only
        reason = prim["reason"]  # the primary decides "verified"; a failed second copy is shown on its own line
        doc |= {"size": d["size"], "sha256": d["sha256"], "counts": d["counts"], "total": manifest["total"]}
        doc["db_counts"] = d["db_counts"]
        doc |= {"db_drift": drift, "primary": prim, "secondary": sec}
    except Exception as e:
        reason = f"{type(e).__name__}: {str(e)[:200]}"
        log.exception("backup failed")
    finally:
        beat.cancel()
        ACTIVE.discard(rid)
        if d:
            os.unlink(d["path"])
    doc |= {"state": "done" if reason is None else "failed", "verified": reason is None, "reason": reason}
    doc["progress"] = {"stage": "Done" if reason is None else "Failed", "pct": 100}
    doc["finished_at"] = datetime.now(UTC).isoformat()
    await db.backup_runs.update_one({"id": rid}, {"$set": doc})
    await db.settings.update_one({"key": "backup_status"}, {"$set": {"value": public(doc)}}, upsert=True)
    if reason:
        await job_runs.item_failed(job, "backup", reason)
    await job_runs.finish(job, {"id": rid, "verified": doc["verified"], "size": doc.get("size")})
    return doc


def public(doc: dict) -> dict:
    keep = ("id", "at", "finished_at", "state", "verified", "reason", "size", "sha256", "total", "why", "env")
    out = {k: doc.get(k) for k in keep}
    if doc.get("primary"):
        out["primary"] = {k: doc["primary"].get(k) for k in ("state", "verified", "reason")}
    if doc.get("secondary"):
        out["secondary"] = backup_offsite.public(doc["secondary"])
    if doc.get("progress"):
        out["progress"] = doc["progress"]
    return out


async def nightly() -> dict:
    """Leader nightly loop. A second copy of the app (or a restart) the same IST night finds the lock and skips."""
    date = datetime.now(UTC).astimezone(IST).strftime("%Y-%m-%d")
    try:
        await db.locks.insert_one({"name": f"backup:{date}", "owner": os.environ.get("HOSTNAME") or "?", "at": date})
    except DuplicateKeyError:
        return {"skipped": f"backup for {date} already taken"}
    for attempt in range(RETRIES + 1):
        r = await run("nightly" if not attempt else f"retry {attempt}")
        if r["verified"] or attempt == RETRIES:
            break
        await asyncio.sleep(RETRY_S)
    for attempt in range(1, RETRIES + 1):  # B4 REQ-977: the Supabase copy alone, again within the hour
        if not r.get("verified") or (r.get("secondary") or {}).get("state") != "failed":
            break
        await asyncio.sleep(RETRY_S)
        r = await run_secondary(r, f"Supabase retry {attempt}")
    await prune()
    return r


async def run_secondary(r: dict, why: str) -> dict:
    """A fresh stream for the Supabase copy only; the run's Emergent copy (and its verdict) stays as it is."""
    d = None
    try:
        d = await asyncio.to_thread(backup_offsite.child, "dump", "-")
        man = {k: d[k] for k in ("counts", "db_counts", "sha256", "size")} | {
            "id": r["id"],
            "env": r["env"],
            "why": why,
        }
        sec = await backup_offsite.copy(
            d, man | {"db": os.environ["DB_NAME"], "at": r["at"]}, r["env"], r["date"], r["id"]
        )
    except Exception as e:  # noqa: BLE001
        sec = {"state": "failed", "verified": False, "reason": f"{type(e).__name__}: {str(e)[:160]}", "format": "parts"}
    finally:
        if d:
            os.unlink(d["path"])
    sec["retries"] = (r.get("secondary") or {}).get("retries", 0) + 1
    r = r | {"secondary": sec}
    await db.backup_runs.update_one({"id": r["id"]}, {"$set": {"secondary": sec}})
    await db.settings.update_one({"key": "backup_status"}, {"$set": {"value": public(r)}}, upsert=True)
    return r


async def prune(now: datetime | None = None) -> int:
    """Both copies older than 30 days, from backup_runs (never by walking a bucket)."""
    cut = ((now or datetime.now(UTC)) - timedelta(days=KEEP_DAYS)).isoformat()
    n = 0
    async for r in db.backup_runs.find({"at": {"$lt": cut}, "pruned": False}, {"_id": 0}):
        p = r.get("primary") or {}
        for k in (p.get("path"), p.get("manifest")):
            if k:
                await storage.delete_object(k)
        await db.backup_runs.update_one({"id": r["id"]}, {"$set": {"pruned": True}})
        n += 1
    await backup_offsite.prune_old(cut)  # B4 REQ-980: the Supabase copies only while a newer verified one exists
    return n


async def start_manual(user: dict) -> str:
    await reap_stale()
    rid = uuid.uuid4().hex[:12]
    await db.backup_runs.insert_one(
        {
            "id": rid,
            "state": "running",
            "verified": False,
            "pruned": False,
            "why": "manual",
            "at": _now_iso(),
            "holder": ME,
            "beat_at": _now_iso(),
        }  # fmt: skip
    )
    RUNNING[rid] = asyncio.create_task(run("manual", user, rid))
    RUNNING[rid].add_done_callback(lambda _t: RUNNING.pop(rid, None))
    return rid


BEAT_S = 15  # B4-r1: a running backup's process stamps beat_at this often
LEASE_S = 60  # no beat for this long = the process that ran it is gone
LEGACY_S = 15 * 60  # a running row from before B4-r1 (no heartbeat): a backup takes ~1 min, never 15


async def _beat(rid: str) -> None:
    while True:
        await asyncio.sleep(BEAT_S)
        try:
            await db.backup_runs.update_one({"id": rid, "state": "running"}, {"$set": {"beat_at": _now_iso()}})
        except Exception:  # noqa: BLE001 — the next beat tries again
            log.warning("backup heartbeat failed", exc_info=True)


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


def _gone(r: dict, now: datetime) -> str | None:
    """Why a "running" row is no longer running (its lease holder is gone), or None while it is alive."""
    if r.get("holder") == ME:  # (other workers of this server have their own pid — only the heartbeat tells)
        return None if r["id"] in ACTIVE or r["id"] in RUNNING else "it stopped on this server"
    if r.get("beat_at"):
        if r["beat_at"] < (now - timedelta(seconds=LEASE_S)).isoformat():
            return f"the server running it stopped (no heartbeat since {r['beat_at'][:19]} UTC)"
        return None
    if (r.get("at") or "") < (now - timedelta(seconds=LEGACY_S)).isoformat():
        return f"the server running it stopped (started {str(r.get('at'))[:19]} UTC, no heartbeat)"
    return None


async def reap_stale() -> list[str]:
    """B4-r1 (on boot and on Back up now): a running row whose lease holder is gone is marked failed at once instead
    of blocking every backup for hours; a backup:now lock left by it is released."""
    now = datetime.now(UTC)
    reaped = []
    async for r in db.backup_runs.find({"state": "running"}, {"_id": 0, "id": 1, "holder": 1, "beat_at": 1, "at": 1}):
        why = _gone(r, now)
        if not why:
            continue
        upd = {"state": "failed", "verified": False, "reason": f"Stopped: {why}", "finished_at": now.isoformat(),
               "progress": {"stage": "Failed", "pct": 100}}  # fmt: skip
        if (await db.backup_runs.update_one({"id": r["id"], "state": "running"}, {"$set": upd})).modified_count:
            reaped.append(r["id"])
            st = (await db.settings.find_one({"key": "backup_status"}, {"_id": 0, "value": 1})) or {}
            if (st.get("value") or {}).get("id") == r["id"]:
                doc = await db.backup_runs.find_one({"id": r["id"]}, {"_id": 0})
                await db.settings.update_one({"key": "backup_status"}, {"$set": {"value": public(doc)}})
    alive = await db.backup_runs.count_documents({"state": "running"})
    if not alive:  # nothing runs: a backup:now lock older than a lease is left over
        cut = (now - timedelta(seconds=LEASE_S)).isoformat()
        await db.locks.delete_one({"name": "backup:now", "at": {"$lt": cut}})
    if reaped:
        log.warning("backup: %d stale running row(s) marked failed: %s", len(reaped), reaped)
    return reaped


async def reap_on_boot() -> None:
    """Now, and once more when a run that was beating as this server stopped has missed a full lease."""
    await reap_stale()
    await asyncio.sleep(LEASE_S + 5)
    await reap_stale()


async def start_supabase_now(user: dict) -> str:
    """B4 REQ-981/982: single-flight across processes — one lock row while it runs, and no other backup running."""
    from core.errors import ApiError

    await reap_stale()
    now = datetime.now(UTC)
    lock = {"name": "backup:now", "owner": ME, "at": now.isoformat()}
    try:
        await db.locks.insert_one(dict(lock))
    except DuplicateKeyError:
        raise ApiError(409, "A backup is already running", "BACKUP_RUNNING") from None
    if await db.backup_runs.find_one({"state": "running"}, {"_id": 1}):
        await db.locks.delete_one({"name": "backup:now", "owner": ME, "at": lock["at"]})
        raise ApiError(409, "A backup is already running", "BACKUP_RUNNING")
    rid = uuid.uuid4().hex[:12]
    await db.backup_runs.insert_one(
        {
            "id": rid,
            "state": "running",
            "verified": False,
            "pruned": False,
            "why": "supabase-now",
            "at": lock["at"],
            "holder": ME,
            "beat_at": lock["at"],
        }  # fmt: skip
    )

    async def go():
        try:
            return await run("supabase-now", user, rid)
        finally:
            await db.locks.delete_one({"name": "backup:now"})

    RUNNING[rid] = asyncio.create_task(go())
    RUNNING[rid].add_done_callback(lambda _t: RUNNING.pop(rid, None))
    return rid
