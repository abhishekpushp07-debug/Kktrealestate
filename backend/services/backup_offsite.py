"""B4 REQ-973…986: the Supabase copy of a backup — the same gzip BSON stream cut into numbered parts (≤ 45 MB, or the
plan's per-file limit if smaller) under {env}/_backups/{date}/{rid}/, a manifest with each part's size + SHA-256 and the
whole stream's SHA-256, every part read back and checked. Room is made by pruning the oldest verified copies first
(root decision B: never below 2 verified, never one newer than the newest verified); a night is skipped only when the
plan would still go above 90 % (customer files fill it). The Emergent copy is untouched by this module."""

import asyncio
import hashlib
import json
import logging
import os
import subprocess
import sys
import tempfile
from datetime import UTC, datetime

import supa
from db import db

log = logging.getLogger("kkt.backup")
BUCKET = "kkt-docs"
PART_MAX = 45 << 20
WARN_PCT, ROOM_PCT, SKIP_PCT, KEEP_MIN, SHORT_DAYS = 75, 75, 90, 2, 7


BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def child(cmd: str, arg: str) -> dict:
    """Q-185: run services/backup_child.py (dump / count) in its own process; blocks this thread, not the GIL."""
    r = subprocess.run([sys.executable, "-m", "services.backup_child", cmd, arg], cwd=BACKEND, env=os.environ.copy(),
                       capture_output=True, text=True, timeout=6 * 3600)  # fmt: skip
    if r.returncode:
        raise RuntimeError(f"backup {cmd} step failed: {(r.stderr or '').strip()[-300:]}")
    return json.loads(r.stdout.strip().splitlines()[-1])


def part_limit() -> int:
    lim = min(PART_MAX, supa.file_limit())
    lab = (os.environ.get("SUPABASE_BACKUP_PART_MB") or "").strip()  # lab runs only (tiny parts)
    return max(1024, min(lim, int(float(lab) * 1024 * 1024))) if lab else lim


class SupaStore:
    """The app's own Supabase client (host proof, own-folder guard, real-storage guard in tests)."""

    def put_file(self, path, f, size):
        return supa.put_file_sync(BUCKET, path, f, "application/gzip", size)

    async def put(self, path, data: bytes):
        return await supa.put(BUCKET, path, data, "application/json")

    def iter(self, path):
        return supa.iter_sync(BUCKET, path)

    async def get(self, path) -> bytes:
        return (await supa.get(BUCKET, path))[0]

    async def delete(self, paths):
        await supa.delete(BUCKET, paths)


class Slice:
    """A seekable window [off, off+n) of the temp archive — one part, streamed (supa retries seek(0))."""

    def __init__(self, path: str, off: int, n: int):
        self.f, self.off, self.n, self.pos = open(path, "rb"), off, n, 0  # noqa: SIM115 — closed by close()
        self.f.seek(off)

    def read(self, k: int = -1) -> bytes:
        k = self.n - self.pos if k is None or k < 0 else min(k, self.n - self.pos)
        b = self.f.read(k) if k > 0 else b""
        self.pos += len(b)
        return b

    def __iter__(self):  # httpx streams an iterable of bytes (with our Content-Length)
        while b := self.read(1 << 16):
            yield b

    def seek(self, p: int, whence: int = 0):
        self.pos = p
        self.f.seek(self.off + p)

    def close(self):
        self.f.close()


def _sha_slice(path: str, off: int, n: int) -> str:
    s, h = Slice(path, off, n), hashlib.sha256()
    try:
        for b in iter(lambda: s.read(1 << 20), b""):
            h.update(b)
    finally:
        s.close()
    return h.hexdigest()


def upload(store, d: dict, prefix: str, progress=None) -> list[dict]:
    """Sync (thread). → parts [{n, path, size, sha256}]."""
    lim, size, parts = part_limit(), d["size"], []
    total = max(1, -(-size // lim))
    for i in range(total):
        off, n = i * lim, min(lim, size - i * lim)
        p = {"n": i + 1, "path": f"{prefix}/part-{i + 1:04d}.part", "size": n, "sha256": _sha_slice(d["path"], off, n)}
        s = Slice(d["path"], off, n)
        try:
            store.put_file(p["path"], s, n)
        finally:
            s.close()
        parts.append(p)
        if progress:
            progress("Supabase copy", (i + 1) / total)
    return parts


def verify(store, parts: list[dict], want_sha: str, want_counts: dict, tmp: str | None = None) -> str | None:
    """Sync (thread): read every part back (per-part SHA-256 + size) into a temp file, then the whole stream's
    SHA-256 and the per-collection counts (counted in a child process, Q-185)."""
    bad: list[int] = []
    fd, back = tempfile.mkstemp(prefix="kkt-backup-check-", dir=tmp or tempfile.gettempdir())
    try:
        whole = hashlib.sha256()
        with os.fdopen(fd, "wb") as f:
            for p in parts:
                h, n = hashlib.sha256(), 0
                for b in store.iter(p["path"]):
                    h.update(b)
                    whole.update(b)
                    n += len(b)
                    f.write(b)
                if n != p["size"] or h.hexdigest() != p["sha256"]:
                    bad.append(p["n"])
        if bad:
            more = f" (and {len(bad) - 1} more)" if len(bad) > 1 else ""
            return f"part {bad[0]} of {len(parts)} SHA-256 differs{more}"
        if whole.hexdigest() != want_sha:
            return "read-back SHA-256 differs"
        got = child("count", back)
        diff = sorted(c for c in set(got) | set(want_counts) if got.get(c, 0) != want_counts.get(c, 0))
        return f"read-back counts differ: {', '.join(diff[:5])}" if diff else None
    finally:
        os.unlink(back)


async def used_bytes() -> int:
    r = await db.storage_ledger.aggregate(
        [
            {"$match": {"provider": "supabase", "real": supa.is_real()}},
            {"$group": {"_id": None, "b": {"$sum": "$bytes"}}},
        ]
    ).to_list(1)
    return r[0]["b"] if r else 0


def _paths(sec: dict) -> list[str]:
    if sec.get("parts"):
        return [p["path"] for p in sec["parts"]] + [sec["manifest"]]
    return [p for p in (sec.get("path"), sec.get("manifest")) if p]  # 3V-A single-file copies


async def drop(store, run: dict) -> int:
    """Delete one run's Supabase objects and their storage_ledger rows. → bytes freed."""
    sec = run.get("secondary") or {}
    paths = _paths(sec)
    if paths:
        await store.delete(paths)
    keys = [supa.key(BUCKET, p) for p in paths]
    freed = sum(r["bytes"] for r in await db.storage_ledger.find({"path": {"$in": keys}}, {"bytes": 1}).to_list(None))
    await db.storage_ledger.delete_many({"provider": "supabase", "path": {"$in": keys}})
    await db.backup_runs.update_one({"id": run["id"]}, {"$set": {"secondary.pruned": True}})
    return freed


def _live_q() -> dict:
    return {"secondary.verified": True, "secondary.pruned": {"$ne": True}}


async def prunable(cut: str | None = None) -> list[dict]:
    """Verified copies that may go, oldest first: older than the newest verified one, keeping ≥ KEEP_MIN verified."""
    live = await db.backup_runs.find(_live_q(), {"_id": 0}).sort("at", 1).to_list(None)
    if len(live) <= KEEP_MIN:
        return []
    out = live[: len(live) - KEEP_MIN]  # the newest verified (and the one before it) are never candidates
    return [r for r in out if cut is None or r["at"] < cut]


async def make_room(store, size: int, used: int, plan_b: int) -> tuple[int, list[str]]:
    """Decision B: before a new copy, prune the oldest verified copies while the copy would take use above 75 %."""
    gone: list[str] = []
    if not plan_b:
        return used, gone
    for r in await prunable():
        if (used + size) * 100 / plan_b <= ROOM_PCT:
            break
        used -= await drop(store, r)
        gone.append(r["id"])
    return used, gone


async def prune_old(cut: str, store=None) -> int:
    """30 days, only while a newer verified copy exists (REQ-980)."""
    store, n = store or SupaStore(), 0
    for r in await prunable(cut):
        await drop(store, r)
        n += 1
    return n


async def kept_days(now: datetime | None = None) -> int | None:
    old = await db.backup_runs.find_one(_live_q(), {"_id": 0, "at": 1}, sort=[("at", 1)])
    if not old:
        return None
    return min(30, ((now or datetime.now(UTC)) - datetime.fromisoformat(old["at"])).days + 1)


async def _record_parts(parts: list[dict], at: str) -> None:
    rows = [
        {"path": supa.key(BUCKET, p["path"]), "bytes": p["size"], "purpose": "backup", "provider": "supabase"}
        | {"bucket": BUCKET, "real": supa.is_real(), "created_at": at}
        for p in parts
    ]
    if rows:
        await db.storage_ledger.insert_many(rows)


async def copy(d: dict, manifest: dict, env: str, date: str, rid: str, progress=None, store=None) -> dict:
    """→ the run's `secondary` block: state ok | failed | skipped | off, reason, parts, storage %, room made."""
    from services import media

    store = store or SupaStore()
    routed = await media.ensure_routing()
    if not routed:
        return {"state": "off", "reason": "Supabase routing is off", "verified": False, "format": "parts"}
    plan_b, size = supa.plan_bytes(), d["size"]
    used, gone = await make_room(store, size, await used_bytes(), plan_b)
    pct = round(used * 100 / plan_b) if plan_b else 0
    after = round((used + size) * 100 / plan_b) if plan_b else 0
    sec = {"state": "write", "reason": None, "verified": False, "format": "parts", "storage_pct": pct}
    sec |= {"room_pruned": gone, "plan_gb": supa.plan_gb()[0]}
    if pct >= WARN_PCT:
        sec["storage_warn"] = f"Supabase storage {pct}% full"
    if after > SKIP_PCT:
        tail = "" if pct > SKIP_PCT else f" (this copy would take it to {after}%)"
        return sec | {"state": "skipped", "reason": f"storage {pct}% full{tail}"}
    prefix = f"{env}/_backups/{date}/{rid}"
    sec |= {"prefix": prefix, "manifest": f"{prefix}/manifest.json", "part_limit": part_limit(), "size": size}
    parts: list[dict] = []
    try:
        parts = await asyncio.to_thread(upload, store, d, prefix, progress)
        sec |= {"parts": parts, "n_parts": len(parts)}
        man = manifest | {"parts": parts, "part_limit": sec["part_limit"], "whole_sha256": d["sha256"]}
        await store.put(sec["manifest"], json.dumps(man, indent=1).encode())
        await _record_parts(parts, datetime.now(UTC).isoformat())
        if progress:
            progress("Checking the Supabase copy", 1.0)
        sec["reason"] = await asyncio.to_thread(
            verify, store, parts, d["sha256"], d["counts"], os.path.dirname(d["path"])
        )
        if sec["reason"] is None and json.loads(await store.get(sec["manifest"])).get("parts") != parts:
            sec["reason"] = "read-back manifest differs"
    except Exception as e:  # noqa: BLE001
        sec["reason"] = f"{type(e).__name__}: {str(e)[:160]}"
    sec["state"] = "ok" if sec["reason"] is None else "failed"
    sec["verified"] = sec["state"] == "ok"
    sec["at"] = datetime.now(UTC).isoformat()
    if not sec["verified"] and parts:  # a failed or corrupt copy never holds room
        try:
            await drop(store, {"id": rid, "secondary": sec})
        except Exception:
            log.exception("could not remove a failed Supabase copy %s", prefix)
    return sec


def public(sec: dict) -> dict:
    keep = ("state", "verified", "reason", "at", "size", "n_parts", "storage_pct", "storage_warn", "plan_gb", "format")
    return {k: sec.get(k) for k in keep if k in sec}
