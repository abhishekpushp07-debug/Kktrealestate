"""BKA3d: the owner app's answer cache for bookings reads (phase-bka3d, root's rules 1–3).
Freshness: one shared write version (db_versions "all") that moves on every write through the database layer
(core/company_scope: scoped and unscoped collections alike; a transaction's writes after its commit). An answer is
kept under the version read before its handler ran and is served only while the version is unchanged — any write
anywhere (website, owner app, jobs, imports …) ends every entry. Rows Mongo removes by itself (TTL) and per-call noise
(rate limits, idempotency) move no version, so an answer that read any of those is never kept.
TTL 60 s is a backstop; entries are bounded per company and in total."""

import inspect
import logging
import os
import time
from collections import OrderedDict
from contextvars import ContextVar

log = logging.getLogger("kkt.answer_cache")

NOISE = frozenset({"rate_limits", "db_versions", "login_events", "idempotency_keys", "idempotency_claims",
                   "owner_app_idempotency", "owner_app_links", "refresh_tokens", "portal_refresh_tokens", "cache",
                   "report_cache", "job_runs"})  # fmt: skip
# per-call / sign-in bookkeeping (a phone's last_seen_at once a minute, rate windows, idempotency, sessions): its
# writes move no version, so an answer that read any of these collections is never kept (READS shows it)
TTL_DELETED = frozenset({"rate_limits", "refresh_tokens", "portal_refresh_tokens", "owner_app_idempotency",
                         "idempotency_keys", "idempotency_claims", "uploads", "login_events", "job_runs",
                         "notifications", "backups", "cache", "report_cache"})  # fmt: skip
NEVER_KEEP = NOISE | TTL_DELETED
TTL_S = float(os.environ.get("OWNER_APP_ANSWER_TTL_S", "60"))
MAX_ENTRIES_CO = int(os.environ.get("OWNER_APP_ANSWER_MAX_CO", "2000"))
MAX_BYTES = int(os.environ.get("OWNER_APP_ANSWER_MAX_BYTES", str(64 * 1024 * 1024)))

READS: ContextVar = ContextVar("kkt_answer_reads", default=None)
LAST: ContextVar = ContextVar("kkt_answer_last", default="live")  # this request's answer: hit | miss | not_kept
_PENDING: dict[int, set] = {}  # an open transaction (session id) → the collections it wrote
_C: OrderedDict = OrderedDict()  # key → (expires, version, company, size, value)
_SIZE = {"all": 0}
STATS = {"hit": 0, "miss": 0, "not_kept": 0, "bumps": 0, "bump_errors": 0, "cleared": 0}


def _raw():
    from db import _db_raw

    return _db_raw.db_versions


def saw(name: str):
    s = READS.get()
    if s is not None:
        s.add(name)


async def bump():
    try:
        await _raw().update_one({"_id": "all"}, {"$inc": {"v": 1}}, upsert=True)
        STATS["bumps"] += 1
    except Exception:  # a write already done must not fail its caller; this process stops keeping answers
        STATS["bump_errors"] += 1
        clear()
        log.exception("write version bump failed")


def wrote(name: str, res):
    """After a write through the database layer: move the version once the write is done (a transaction's: at its
    commit, uow.unit_of_work → committed())."""
    if name in NOISE:
        return res
    from services import txn_ctx

    s = txn_ctx.active()
    if s is not None and getattr(s, "in_transaction", False):
        _PENDING.setdefault(id(s), set()).add(name)
        return res
    if not inspect.isawaitable(res):
        return res

    async def done():
        out = await res
        await bump()
        return out

    return done()


async def committed(session):
    if _PENDING.pop(id(session), None):
        await bump()


def aborted(session):
    _PENDING.pop(id(session), None)


async def version() -> int:
    d = await _raw().find_one({"_id": "all"}, {"v": 1})
    return (d or {}).get("v", 0)


def clear(company: str | None = None):
    for k in [k for k, e in _C.items() if company is None or e[2] == company]:
        _SIZE["all"] -= _C.pop(k)[3]
        STATS["cleared"] += 1


def _keep(key, ver, company, value, size):
    if size > MAX_BYTES // 8:
        return
    old = _C.pop(key, None)
    if old:
        _SIZE["all"] -= old[3]
    _C[key] = (time.monotonic() + TTL_S, ver, company, size, value)
    _SIZE["all"] += size
    mine = [k for k, e in _C.items() if e[2] == company]
    for k in mine[: max(0, len(mine) - MAX_ENTRIES_CO)]:  # the company's oldest first
        _SIZE["all"] -= _C.pop(k)[3]
    while _SIZE["all"] > MAX_BYTES and _C:
        _SIZE["all"] -= _C.popitem(last=False)[1][3]


async def answer(key: tuple, company: str, compute, size_of):
    """The kept answer for `key` if no write happened since it was made, else compute (and keep it, unless it read
    a collection whose changes move no version)."""
    ver = await version()
    e = _C.get(key)
    if e and e[0] > time.monotonic() and e[1] == ver:
        _C.move_to_end(key)
        STATS["hit"] += 1
        LAST.set("hit")
        return e[4]
    STATS["miss"] += 1
    seen: set = set()
    tok = READS.set(seen)
    try:
        value = await compute()
    finally:
        READS.reset(tok)
    if seen & NEVER_KEEP or not seen:
        STATS["not_kept"] += 1
        LAST.set("not_kept")
        return value
    LAST.set("miss")
    if await version() == ver:  # a write that landed during the compute: serve it, don't keep it
        _keep(key, ver, company, value, size_of(value))
    return value
