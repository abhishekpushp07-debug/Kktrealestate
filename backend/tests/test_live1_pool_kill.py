"""LIVE1 (fixed on the chain by BW1 + PDF1): a CUS-1 statement book whose pool worker is killed — while idle, or
mid-render — finishes or fails cleanly ("stopped") within the render timeout; it never hangs (live 314ddcb waits forever)."""

import asyncio
import os
import signal
import time
from pathlib import Path

import httpx
import pytest

from reports_powerful import export_pool as P
from tests.conftest import TEST_PASSWORD, session_token

URL = "/api/powerful/cus/CUS-1/export/pdf?background=true"


@pytest.fixture
def client(monkeypatch):
    import db as dbm
    from server import app

    monkeypatch.setattr(
        dbm.client, "_io_loop", None
    )  # FLK1: an earlier module on this worker may have bound it to its (closed) loop

    monkeypatch.setattr(P, "RENDER_TIMEOUT_S", 60)
    P.shutdown(5)
    yield lambda: httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t", timeout=120)
    P.shutdown(5)


def _busy(pid: int) -> bool:
    try:
        return Path(f"/proc/{pid}/stat").read_text().split(") ", 1)[1][0] == "R"
    except OSError:
        return False


async def _book(c, h, kill_mid: bool) -> tuple[str, bool]:
    r = await c.post(URL, json={"filters": {}}, headers=h)
    assert r.status_code == 202, r.text
    jid, killed, end = r.json()["id"], False, time.monotonic() + 90
    while time.monotonic() < end:
        if kill_mid and not killed and P._POOL is not None:
            for w in list(P._POOL._pool):
                if _busy(w.pid):
                    os.kill(w.pid, signal.SIGKILL)
                    killed = True
        st = (await c.get(f"/api/powerful/books/{jid}", headers=h)).json()["status"]
        if st != "running":
            return st, killed
        await asyncio.sleep(0.005 if kill_mid else 0.2)
    return "HUNG", killed


def test_a_statement_book_survives_a_worker_killed_while_idle_or_mid_render(client):
    h = {"Authorization": f"Bearer {session_token('admin@kkt.in', TEST_PASSWORD)}"}

    async def go():
        async with client() as c:
            first = await P.run(os.getpid)
            os.kill(first, signal.SIGKILL)  # idle
            await asyncio.sleep(0.5)
            idle, _ = await _book(c, h, False)
            mid = []
            for _ in range(5):  # until one kill lands mid-render
                mid.append(await _book(c, h, True))
                if mid[-1][1]:
                    break
            after, _ = await _book(c, h, False)
            return idle, mid, after

    idle, mid, after = asyncio.run(go())
    assert idle == "done"
    assert all(st in ("done", "stopped") for st, _ in mid), mid
    assert mid[-1][1] and mid[-1][0] == "stopped", mid  # a kill landed mid-render → a clean "stopped", no hang
    assert after == "done"
