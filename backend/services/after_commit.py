"""REQ-111: non-critical follow-up work (audit surface snapshots, auto documents) runs after the response is sent.

Inside a request, `defer(key, fn, item)` queues `fn(items)`; the same key in one request is coalesced (items accumulate,
the last fn wins). The middleware hands the queue to `flush()` once the response is ready; batches from all requests run
one at a time, in arrival order. Outside a request (jobs, seeders, tests calling services directly) the work runs inline."""

import asyncio
import logging
from contextvars import ContextVar

PENDING: ContextVar[dict | None] = ContextVar("kkt_after_commit", default=None)
_TASKS: set[asyncio.Task] = set()
_LOCK: dict[str, asyncio.Semaphore] = {}
_QUEUED: dict[str, int] = {}
_WAITING: dict = {}  # snapshot lane: context key → [fn, audit ids] not started yet
TIMING: ContextVar[dict | None] = ContextVar("after_commit_timing", default=None)  # 3J diagnostics
log = logging.getLogger("kkt.after_commit")


async def defer(key, fn, item=None):
    q = PENDING.get()
    if q is None:
        await fn([item] if item is not None else [])
        return
    prev = q.pop(key, None)
    items = (prev[1] if prev else []) + ([item] if item is not None else [])
    q[key] = (fn, items)


async def at_commit(key, fn, item):
    """R2: run fn(items) right AFTER the commit instead of inside the transaction (hot shared docs — report stamps,
    tower/project unit counts — made concurrent saves abort on write conflicts). It runs before the response leaves
    (capture's "core" step) or, outside a request, by the transaction runner itself; exactly once either way. An
    aborted attempt's queue is dropped with it, so a retried transaction still applies it once."""
    box = {"item": item, "done": False}

    async def core(entries):
        for f, boxes in entries:
            todo = [b for b in boxes if not b["done"]]
            if todo:
                await f([b["item"] for b in todo])
                for b in todo:
                    b["done"] = True

    async def run(boxes):
        await core([(fn, boxes)])

    run.core, run.core_arg = core, fn
    await defer(key, run, box)


_WIDTH = {"snapshot": 4}  # 3J: snapshot batches are read-only; 4 at a time keeps a burst of writes inside the 5 s bound


def _lock(lane: str) -> asyncio.Semaphore:
    return _LOCK.setdefault(lane, asyncio.Semaphore(_WIDTH.get(lane, 1)))


def _lane(key) -> str:  # 3I: audit surface snapshots are heavy; letters / notifications never queue behind them
    return "snapshot" if isinstance(key, tuple) and key and key[0] == "snapshot" else "user"


async def capture(q: dict | None):
    """3J: the commit-time part of queued work (e.g. the booking's money rows for a REQ-111 snapshot), run before the
    response leaves, so it can never lag; the rest still runs after the response."""
    by: dict = {}
    for fn, items in (q or {}).values():
        if (c := getattr(fn, "core", None)) is not None:
            by.setdefault(c, []).append((fn.core_arg, items))
    for r in await asyncio.gather(*(c(entries) for c, entries in by.items()), return_exceptions=True):
        if isinstance(r, Exception):
            log.error("after-commit capture failed: %r", r)


def flush(q: dict | None):
    if not q:
        return
    batch = [v for k, v in q.items() if _lane(k) == "user"]
    if batch:
        _spawn("user", batch)
    fresh = []
    for k, (fn, items) in q.items():
        if _lane(k) != "snapshot":
            continue
        if k in _WAITING:  # 3J: a snapshot for this context is still queued — it takes these entries too (one read)
            _WAITING[k][0] = fn
            _WAITING[k][1].extend(items)
        else:
            _WAITING[k] = [fn, list(items)]
            fresh.append(k)
    for k in fresh:  # one task per context: a request touching many contexts cannot hold the lane for all of them
        _spawn("snapshot", [k])


def _spawn(lane: str, batch: list):
    import time

    spawned, behind = time.perf_counter(), _QUEUED.get(lane, 0)
    _QUEUED[lane] = behind + 1

    async def run():
        from services import duty

        async with _lock(lane):
            locked = time.perf_counter()
            await duty.idle()  # 3I: in-flight requests on this worker finish first (≤ 0.25 s)
            TIMING.set({"spawned": spawned, "locked": locked, "idle_done": time.perf_counter(), "behind": behind})
            _QUEUED[lane] -= 1
            for job in batch:
                fn, items = _WAITING.pop(job) if lane == "snapshot" else job
                try:
                    await fn(items)
                except Exception:
                    log.exception("after-commit task failed")

    t = asyncio.create_task(run())
    _TASKS.add(t)
    t.add_done_callback(_TASKS.discard)


async def drain(timeout: float = 30.0) -> int:
    """Wait for queued follow-up work (shutdown, /api/health?drain, tests). Returns the number still pending."""
    if _TASKS:
        from services import duty

        duty.INFLIGHT[0] -= 1  # 3I: a request waiting for background work must not hold that work back
        try:
            await asyncio.wait(list(_TASKS), timeout=timeout)
        finally:
            duty.INFLIGHT[0] += 1
    return len(_TASKS)
