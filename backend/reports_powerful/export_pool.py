"""A1-e: one separate process for PDF / Excel (pure-Python CPU would hold the GIL). Its worker is a daemon, and
`shutdown()` (lifespan) terminates it within a timeout, so reloads, redeploys and graceful stops never wait on it."""

import asyncio
import multiprocessing

_POOL = None


def _pool():
    global _POOL
    if _POOL is None:
        _POOL = multiprocessing.get_context("spawn").Pool(processes=1)  # Pool workers are daemonic
    return _POOL


async def run(fn, *a):
    from services import wording

    prof = wording.profile()
    if prof[0] != wording.CLASSIC:  # MC4: a Standard English company's file gets its wording in the worker too
        fn, a = wording.run_as, (prof, fn, *a)
    loop, fut = asyncio.get_running_loop(), None
    fut = loop.create_future()

    def done(v):
        loop.call_soon_threadsafe(lambda: fut.done() or fut.set_result(v))

    def fail(e):
        loop.call_soon_threadsafe(lambda: fut.done() or fut.set_exception(e))

    _pool().apply_async(fn, a, callback=done, error_callback=fail)
    return await fut


def shutdown(timeout: float = 5.0) -> None:
    global _POOL
    p, _POOL = _POOL, None
    if p is None:
        return
    p.terminate()
    t = __import__("threading").Thread(target=p.join, daemon=True)
    t.start()
    t.join(timeout)
