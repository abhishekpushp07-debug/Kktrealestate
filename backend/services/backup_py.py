"""3V-A REQ-735…741: nightly Python backup (no mongodump). One gzip stream of BSON frames {"c": collection, "d": doc},
a SHA-256 manifest with per-collection counts, two independent private copies:
  primary   — Emergent object storage, kkt-erp/backups/{env}/{date}/ (STAY path, never public);
  secondary — Supabase kkt-docs, {env}/_backups/{date}/ — only when Supabase routing is on, skipped (amber) above 80 %
              of the plan or above the plan's per-file limit.
Each copy is read back and checked (SHA-256 + frame counts = manifest). The temp file lives in /tmp — never the app
folder or the DB (REQ-741). One run per IST night across all copies (locks row `backup:<date>`, REQ-740); a failed
night is retried 3× within the hour (REQ-737); both copies are pruned at 30 days (backup_runs, never a bucket walk)."""

import asyncio
import gzip
import hashlib
import json
import logging
import os
import tempfile
import uuid
from datetime import UTC, datetime, timedelta, timezone

import bson
from pymongo.errors import DuplicateKeyError

import storage
import supa
from db import db

log = logging.getLogger("kkt.backup")
EXCLUDE = {"refresh_tokens", "idempotency_keys", "backups", "backup_files.files", "backup_files.chunks", "login_events"}
KEEP_DAYS = 30
RETRIES, RETRY_S = 3, 15 * 60
SECONDARY_BUCKET = "kkt-docs"
IST = timezone(timedelta(hours=5, minutes=30))
RUNNING: dict = {}  # run id → asyncio task (manual "Download backup now")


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


def dump(d) -> dict:
    """Sync (run in a thread) with a pymongo db. → {path, counts, db_counts, sha256, size}."""
    fd, path = tempfile.mkstemp(prefix="kkt-backup-", suffix=".bson.gz", dir=tmp_dir())
    counts, db_counts = {}, {}
    with os.fdopen(fd, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", compresslevel=6, mtime=0) as gz:
        for c in sorted(d.list_collection_names()):
            if c in EXCLUDE or c.startswith("system."):
                continue
            db_counts[c] = d[c].count_documents({})  # taken just before this collection's stream
            n = 0
            for doc in d[c].find({}, batch_size=500):
                gz.write(bson.encode({"c": c, "d": doc}))
                n += 1
            counts[c] = n
    return {
        "path": path,
        "counts": counts,
        "db_counts": db_counts,
        "sha256": _sha_file(path),
        "size": os.path.getsize(path),
    }


def secondary_plan(routing: bool, used: int, plan: int, size: int, limit: int) -> tuple[str, str | None]:
    """→ (state, reason): 'write' | 'off' (routing off) | 'amber' (skipped, shown amber)."""
    if not routing:
        return "off", "Supabase routing is off"
    if plan and used * 100 / plan > 80:
        return "amber", f"Supabase storage is {round(used * 100 / plan)} % of the plan — second copy skipped"
    if size > limit:
        return "amber", f"Backup is bigger than the {limit >> 20} MB per-file limit — second copy skipped"
    return "write", None


async def _supabase_used() -> int:
    r = await db.storage_ledger.aggregate(
        [
            {"$match": {"provider": "supabase", "real": supa.is_real()}},
            {"$group": {"_id": None, "b": {"$sum": "$bytes"}}},
        ]
    ).to_list(1)
    return r[0]["b"] if r else 0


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
        got = frame_counts(back)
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
    doc |= {"state": "running", "verified": False, "pruned": False}
    await db.backup_runs.update_one({"id": rid}, {"$set": doc}, upsert=True)
    job = await job_runs.start("BACKUP_PY", {"why": why})
    d, reason = None, None
    try:
        d = await asyncio.to_thread(dump, storage._db())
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
        routed = await __import__("services.media", fromlist=["x"]).ensure_routing()  # 3V-D r1: no request needed
        state, why2 = secondary_plan(routed, await _supabase_used(), supa.plan_bytes(), d["size"], supa.file_limit())
        sec = {"state": state, "reason": why2, "verified": False}
        if state == "write":
            sp = f"{env}/_backups/{date}/{rid}"
            sec |= {"path": f"{sp}.bson.gz", "manifest": f"{sp}.manifest.json"}
            try:
                await asyncio.to_thread(_send, supa.put_file_sync, SECONDARY_BUCKET, sec["path"], d)
                await supa.put(SECONDARY_BUCKET, sec["manifest"], json.dumps(manifest).encode(), "application/json")
                await db.storage_ledger.insert_one(
                    {"path": supa.key(SECONDARY_BUCKET, sec["path"]), "bytes": d["size"], "purpose": "backup"}
                    | {
                        "provider": "supabase",
                        "bucket": SECONDARY_BUCKET,
                        "real": supa.is_real(),
                        "created_at": doc["at"],
                    }
                )
                sec["reason"] = await asyncio.to_thread(
                    _check_copy,
                    tmp_dir(),
                    supa.iter_sync(SECONDARY_BUCKET, sec["path"]),
                    d["sha256"],
                    d["counts"],
                )
                sec["state"] = "ok" if sec["reason"] is None else "failed"
            except Exception as e:  # noqa: BLE001
                sec |= {"state": "failed", "reason": f"second copy failed: {type(e).__name__}: {str(e)[:120]}"}
            sec["verified"] = sec["state"] == "ok"
        reason = prim["reason"]  # the primary decides "verified"; a failed second copy is shown on its own line
        doc |= {"size": d["size"], "sha256": d["sha256"], "counts": d["counts"], "total": manifest["total"]}
        doc["db_counts"] = d["db_counts"]
        doc |= {"db_drift": drift, "primary": prim, "secondary": sec}
    except Exception as e:
        reason = f"{type(e).__name__}: {str(e)[:200]}"
        log.exception("backup failed")
    finally:
        if d:
            os.unlink(d["path"])
    doc |= {"state": "done" if reason is None else "failed", "verified": reason is None, "reason": reason}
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
    for c in ("primary", "secondary"):
        if doc.get(c):
            out[c] = {k: doc[c].get(k) for k in ("state", "verified", "reason")}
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
    await prune()
    return r


async def prune(now: datetime | None = None) -> int:
    """Both copies older than 30 days, from backup_runs (never by walking a bucket)."""
    cut = ((now or datetime.now(UTC)) - timedelta(days=KEEP_DAYS)).isoformat()
    n = 0
    async for r in db.backup_runs.find({"at": {"$lt": cut}, "pruned": False}, {"_id": 0}):
        p, s = r.get("primary") or {}, r.get("secondary") or {}
        for k in (p.get("path"), p.get("manifest")):
            if k:
                await storage.delete_object(k)
        if s.get("path"):
            await supa.delete(SECONDARY_BUCKET, [s["path"], s["manifest"]])
        await db.backup_runs.update_one({"id": r["id"]}, {"$set": {"pruned": True}})
        n += 1
    return n


async def start_manual(user: dict) -> str:
    rid = uuid.uuid4().hex[:12]
    await db.backup_runs.insert_one(
        {"id": rid, "state": "running", "verified": False, "pruned": False, "why": "manual"}
    )
    RUNNING[rid] = asyncio.create_task(run("manual", user, rid))
    RUNNING[rid].add_done_callback(lambda _t: RUNNING.pop(rid, None))
    return rid
