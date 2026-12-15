"""BW1-r1: a quick Powerful export that finds the shared export worker busy (≤ 2 s grace) becomes a book job on the CUS-1
contract (202 + job → /powerful/books/{id} → the file) with the same file, file name and one History row; idle, it is
the 200 + file of today. Forced busy in process (the in-flight count held), against the test DB."""

import asyncio
import io
import time

import httpx
import pytest
from openpyxl import load_workbook

from reports_powerful import export_pool as P
from tests.conftest import TEST_PASSWORD, session_token


def _cells(data: bytes):
    wb = load_workbook(io.BytesIO(data))
    return {ws.title: [[c.value for c in row] for row in ws.iter_rows()] for ws in wb.worksheets}


@pytest.fixture
def client(monkeypatch):
    import db as dbm
    from server import app

    monkeypatch.setattr(
        dbm.client, "_io_loop", None
    )  # FLK1: an earlier module on this worker may have bound it to its (closed) loop

    monkeypatch.setattr(P, "GRACE_S", 0.3)
    P.shutdown(5)
    yield lambda: httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t", timeout=120)
    P.shutdown(5)


async def _audits(code: str, since: str) -> int:
    from db import db

    return await db.audit_logs.count_documents({"action": "report.powerful.export", "entity_id": code,
                                                "created_at": {"$gte": since}})  # fmt: skip


def test_a_busy_worker_turns_the_quick_export_into_the_same_file_as_a_job(client):
    h = {"Authorization": f"Bearer {session_token('admin@kkt.in', TEST_PASSWORD)}"}
    url = "/api/powerful/sal/SAL-1/export/xlsx"

    async def go():
        from utils import now_iso

        since = now_iso()
        async with client() as c:
            P._INFLIGHT[0] += 1  # the worker is busy
            try:
                t = time.monotonic()
                r = await c.post(url, json={"filters": {}}, headers=h)
                waited = time.monotonic() - t
            finally:
                P._INFLIGHT[0] -= 1
            assert r.status_code == 202, r.text
            job = r.json()
            assert {job["status"], job["format"], job["code"], job["kind"]} == {"running", "xlsx", "SAL-1", "powerful"}
            assert job["message"] == "Preparing your file…" and job["filename"].endswith(".xlsx") and waited < 5
            for _ in range(240):
                st = (await c.get(f"/api/powerful/books/{job['id']}", headers=h)).json()
                if st["status"] != "running":
                    break
                await asyncio.sleep(0.5)
            assert st["status"] == "done", st
            f = await c.get(f"/api/powerful/books/{job['id']}/file", headers=h)
            s = await c.post(url, json={"filters": {}}, headers=h)  # idle now: today's 200 + file
            assert f.status_code == s.status_code == 200
            assert f.headers["content-disposition"] == s.headers["content-disposition"]
            assert f.headers["content-type"] == s.headers["content-type"]
            assert _cells(f.content) == _cells(s.content)
            assert await _audits("SAL-1", since) == 2  # one History row per export, converted or not
            assert P._INFLIGHT[0] == 0

    asyncio.run(go())


def test_reserve_is_check_and_claim():
    async def go():
        a, b = await asyncio.gather(P.reserve(0.2), P.reserve(0.2))  # two quick exports, one idle worker
        assert (a is None) != (b is None)
        (a or b).release()
        c = await P.reserve(0.2)
        assert c is not None and P._INFLIGHT[0] == 1
        c.release()
        c.release()  # a second release is a no-op
        assert P._INFLIGHT[0] == 0

    asyncio.run(go())
