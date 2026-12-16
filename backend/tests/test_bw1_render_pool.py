"""BW1: every book render (Universal, history export, Powerful) goes to the one shared export worker, off the API's loop
and GIL; the worker gets the request's clock and money scale; a dead or stuck worker fails the build (the callers'
existing "stopped" path) and the pool restarts on the next call."""

import asyncio
import os
import re
import time
from pathlib import Path

import pytest

from reports_powerful import export_pool as P

B = Path(__file__).resolve().parents[1]


def ctx_probe():
    from reports_universal import engine as E
    from services import clock

    return str(clock.business_tz()), clock.AS_OF.get(), E.SCALE.get(), os.getpid()


def steps(n, progress):
    for i in range(n):
        progress(i + 1, n)
        time.sleep(0.05)
    return n


def die():
    os._exit(3)


def stuck():
    time.sleep(60)


def _run(coro):
    return asyncio.run(coro)


@pytest.fixture(autouse=True)
def _fresh_pool():
    P.shutdown(5)
    yield
    P.shutdown(5)


def test_the_worker_builds_with_the_request_clock_and_scale():
    from datetime import UTC, datetime

    from reports_universal import engine as E
    from services import clock

    async def go():
        clock.set_business_tz("Asia/Dubai")
        clock.AS_OF.set(datetime(2026, 3, 1, 5, 0, tzinfo=UTC))
        E.SCALE.set("lakh")
        try:
            return await P.run_ctx(ctx_probe)
        finally:
            clock.set_business_tz(None)

    tz, as_of, scale, pid = _run(go())
    assert (tz, as_of.isoformat(), scale) == ("Asia/Dubai", "2026-03-01T05:00:00+00:00", "lakh") and pid != os.getpid()


def test_progress_comes_back_to_the_parent():
    seen = []

    async def go():
        return await P.run_ctx(steps, 5, progress=lambda i, n: seen.append((i, n)))

    assert _run(go()) == 5
    deadline = time.time() + 5
    while len(seen) < 5 and time.time() < deadline:
        time.sleep(0.05)
    assert seen == [(i, 5) for i in range(1, 6)]


def test_a_dead_worker_fails_the_build_and_the_pool_restarts():
    async def go():
        with pytest.raises(P.RenderFailed):
            await P.run(die)
        return await P.run_ctx(ctx_probe)  # a fresh pool answers

    assert _run(go())[3] != os.getpid()


def test_a_stuck_render_stops_at_the_timeout(monkeypatch):
    monkeypatch.setattr(P, "RENDER_TIMEOUT_S", 2)

    async def go():
        t = time.monotonic()
        with pytest.raises(P.RenderFailed):
            await P.run(stuck)
        return time.monotonic() - t

    assert _run(go()) < 10


def test_the_loop_stays_free_during_a_render():
    async def go():
        ticks = []

        async def tick():
            for _ in range(20):
                t = time.perf_counter()
                await asyncio.sleep(0.05)
                ticks.append(time.perf_counter() - t)

        await asyncio.gather(P.run_ctx(steps, 20, progress=lambda i, n: None), tick())
        return max(ticks)

    assert _run(go()) < 0.5


def test_universal_and_history_render_in_the_shared_worker():
    uni, hist = (B / "routers/universal.py").read_text(), (B / "routers/history.py").read_text()
    assert "export_pool.run_ctx(export_pool.uni_pdf" in uni and "export_pool.run_ctx(BK.xlsx" in uni
    assert "export_pool.run_ctx(" in hist
    for src in (uni, hist):
        assert not re.search(r"to_thread\((BK\.|_xlsx|_pdf)", src)
