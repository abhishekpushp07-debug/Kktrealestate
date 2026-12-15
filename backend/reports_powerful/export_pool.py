"""A1-e: one separate process for PDF / Excel (pure-Python CPU would hold the GIL). Its worker is a daemon, and
`shutdown()` (lifespan) terminates it within a timeout, so reloads, redeploys and graceful stops never wait on it.
BW1: the one shared pool for every book render (Powerful exports, Universal books, the history export). Started
lazily; a worker that dies or a render over RENDER_TIMEOUT_S fails the waiting builds with the caller's existing
error path and the pool is restarted on the next call. `run_ctx` carries the request's clock / money scale."""

import asyncio
import multiprocessing
import os
import threading

_POOL = None
_Q = None  # BW1: progress from the worker → the parent's callbacks
_PROG: dict = {}
_N = [0]
RENDER_TIMEOUT_S = float(os.environ.get("EXPORT_RENDER_TIMEOUT_S") or 600)


_INFLIGHT = [0]  # BW1-r1: renders submitted and not finished (queued + running), counted on the loop thread
GRACE_S = 2.0


class RenderFailed(RuntimeError):
    pass


class Reservation:
    """The idle worker, held for one quick export: its render runs next with nothing queued ahead of it."""

    used = False

    def release(self) -> None:
        if not self.used:  # a cache hit never rendered: the worker is free again
            self.used = True
            _INFLIGHT[0] -= 1


async def reserve(grace: float | None = None) -> Reservation | None:
    """BW1-r1: wait ≤ `grace` s for an idle worker and claim it (check-and-claim with no await between, so two
    quick exports can't both see it idle); None = still busy → the caller builds a book job instead."""
    end = asyncio.get_running_loop().time() + (GRACE_S if grace is None else grace)
    while _INFLIGHT[0]:
        if asyncio.get_running_loop().time() >= end:
            return None
        await asyncio.sleep(0.05)
    _INFLIGHT[0] += 1
    return Reservation()


def _init(q):
    global _Q
    _Q = q


def _reader(q):
    while True:
        tok, i, n = q.get()
        cb = _PROG.get(tok)
        if cb:
            cb(i, n)


def _replaced(p) -> bool:
    """PDF1: a worker killed while idle holds the task queue's lock — the Pool's replacement then never gets a task."""
    return {w.pid for w in p._pool} != p._kkt_pids or any(w.exitcode is not None for w in p._pool)


def _pool():
    global _POOL
    if _POOL is not None and _replaced(_POOL):
        _restart(_POOL)
    if _POOL is None:
        ctx = multiprocessing.get_context("spawn")
        q = ctx.SimpleQueue()
        _POOL = ctx.Pool(processes=1, initializer=_init, initargs=(q,))  # Pool workers are daemonic
        _POOL._kkt_pids = {w.pid for w in _POOL._pool}
        threading.Thread(target=_reader, args=(q,), daemon=True).start()
    return _POOL


def _restart(p) -> None:
    global _POOL
    if _POOL is p:
        _POOL = None
        for w in list(p._pool):  # PDF1: terminate() can block on a queue lock a dead worker held — never on the loop
            w.kill()
        threading.Thread(target=p.terminate, daemon=True).start()


async def run(fn, *a, res: Reservation | None = None):
    if res is None or res.used:
        _INFLIGHT[0] += 1
    else:
        res.used = True
    try:
        return await _run(fn, *a)
    finally:
        _INFLIGHT[0] -= 1


async def _run(fn, *a):
    from services import wording

    prof = wording.profile()
    if prof[0] != wording.CLASSIC:  # MC4: a Standard English company's file gets its wording in the worker too
        fn, a = wording.run_as, (prof, fn, *a)
    loop, p = asyncio.get_running_loop(), _pool()
    fut = loop.create_future()

    def done(v):
        loop.call_soon_threadsafe(lambda: fut.done() or fut.set_result(v))

    def fail(e):
        loop.call_soon_threadsafe(lambda: fut.done() or fut.set_exception(e))

    p.apply_async(fn, a, callback=done, error_callback=fail)
    workers, end = list(p._pool), loop.time() + RENDER_TIMEOUT_S
    while not fut.done():  # BW1: a dead worker never answers; a stuck one is stopped at the timeout
        await asyncio.wait([fut], timeout=1)
        if fut.done():
            break
        if any(w.exitcode is not None for w in workers) or _replaced(p) or loop.time() > end:
            _restart(p)
            raise RenderFailed("The file builder stopped — try again")
    return fut.result()


def _with_ctx(ctx, prog_tok, fn, *a):
    """In the worker: the caller's business time zone, as-of and money scale, then the render."""
    from reports_universal import engine as E
    from services import clock

    clock.set_business_tz(ctx["tz"])
    clock.AS_OF.set(ctx["as_of"])
    E.SCALE.set(ctx["scale"])
    if prog_tok is None:
        return fn(*a)
    return fn(*a, lambda i, n: _Q.put((prog_tok, i, n)))


async def run_ctx(fn, *a, progress=None):
    """BW1: `fn(*a[, progress])` in the shared worker with this request's clock and scale; `progress(i, n)` (if given)
    is called back in the parent, from a reader thread."""
    from reports_universal import engine as E
    from services import clock

    ctx = {"tz": str(clock.business_tz()), "as_of": clock.AS_OF.get(), "scale": E.SCALE.get()}
    tok = None
    if progress is not None:
        _N[0] += 1
        tok = _N[0]
        _PROG[tok] = progress
    try:
        return await run(_with_ctx, ctx, tok, fn, *a)
    finally:
        _PROG.pop(tok, None)


def uni_pdf(b, keys, meta, progress=None):
    """The Universal book's PDF; returns the meta too (the render fills meta["pages"])."""
    from reports_universal import book as BK

    return BK.pdf(b, keys, meta, progress), meta


def worker_rss_kb() -> int | None:
    p = _POOL
    if p is None or not p._pool:
        return None
    with open(f"/proc/{p._pool[0].pid}/status") as fh:
        return next(int(ln.split()[1]) for ln in fh if ln.startswith("VmRSS:"))


def shutdown(timeout: float = 5.0) -> None:
    global _POOL
    p, _POOL = _POOL, None
    if p is None:
        return
    p.terminate()
    t = __import__("threading").Thread(target=p.join, daemon=True)
    t.start()
    t.join(timeout)
