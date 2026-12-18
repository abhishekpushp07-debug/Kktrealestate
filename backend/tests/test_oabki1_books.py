"""OABK-I1 (12.0.1, REQ-1640…1642): POST /owner-app/v1/books under the owner-app Idempotency-Key, GET /books (this
phone's own books) and Content-Disposition exposed on the owner-app file routes. In-process, no server."""

import asyncio
from datetime import UTC, datetime, timedelta

import pytest

from core.errors import ApiError
from routers import owner_app as OA
from routers import owner_app_books as BKS
from routers import owner_app_books_start as BS
from routers import owner_app_documents as DOCS
from routers import owner_app_writer as W
from tests.test_bka3a_customers import Store, _req

LINK = {"id": "L1", "company_id": "co1"}
D = (LINK, {"id": "u1", "company_id": "co1"})
BODY = {"kind": "prj-1", "format": "xlsx", "filters": {}}


@pytest.fixture
def books(monkeypatch):
    s, made = Store(), []
    monkeypatch.setattr(W.db, "owner_app_idempotency", s, raising=False)
    monkeypatch.setattr(W.cs, "LOCKED", set())
    monkeypatch.setattr(OA, "web_user", lambda u: u)
    monkeypatch.setattr(OA, "book_registry", lambda: [{"id": "PRJ-1"}])
    monkeypatch.setattr(BKS, "may_make", lambda wu, code: True)
    monkeypatch.setattr(BKS, "parse", lambda spec, f, o: f)
    monkeypatch.setattr(OA, "client_ip", lambda r: "10.0.0.1")

    async def options(wu):
        return {}

    async def start(code, fmt, fd, wu, link, ip, base):
        await asyncio.sleep(0.05)
        made.append(code)
        return {"id": f"b{len(made)}"}

    monkeypatch.setattr(OA, "options", options)
    monkeypatch.setattr(BKS, "start", start)
    return made


def _start(body=BODY, key="k-book-0001"):
    return BS.book_start(_req(body, key, path="/owner-app/v1/books"), body, D)


def test_a_resend_with_the_same_key_is_the_first_answer_and_starts_nothing(books):
    first = asyncio.run(_start())
    again = asyncio.run(_start())
    assert (first.status_code, again.status_code, books) == (202, 202, ["PRJ-1"])
    assert again.body == first.body and again.headers["idempotent-replay"] == "true"
    assert first.headers["cache-control"] == again.headers["cache-control"] == "no-store"


def test_concurrent_resends_start_one_book(books):
    async def go():
        return await asyncio.gather(*[_start() for _ in range(5)])

    rs = asyncio.run(go())
    assert {r.body for r in rs} == {rs[0].body} and books == ["PRJ-1"]


def test_no_key_is_428_and_a_new_key_is_a_new_book(books):
    with pytest.raises(ApiError) as e:
        asyncio.run(_start(key=None))
    assert (e.value.status_code, e.value.code, books) == (428, "IDEMPOTENCY_KEY_REQUIRED", [])
    asyncio.run(_start(key="k-book-0001"))
    asyncio.run(_start(key="k-book-0002"))
    assert books == ["PRJ-1", "PRJ-1"]


def test_a_refused_book_runs_no_builder(books, monkeypatch):
    monkeypatch.setattr(BKS, "may_make", lambda wu, code: False)
    r = asyncio.run(_start(key="k-book-0003"))
    assert (r.status_code, books, W.db.owner_app_idempotency.rows) == (403, [], {})  # a 403 is never kept by the key


class _Cur:
    def __init__(self, rows):
        self.rows = rows

    def sort(self, k, d):
        self.rows.sort(key=lambda r: r[k], reverse=d < 0)
        return self

    def limit(self, n):
        self.rows = self.rows[:n]
        return self

    async def to_list(self, n):
        return self.rows


def test_the_list_is_this_links_books_in_its_company_recent_first(monkeypatch):
    now = datetime.now(UTC)
    rows = [{"id": f"b{i}", "company_id": c, "oa": True, "oa_link": lk, "created_at_dt": now - timedelta(hours=h),
             "code": "PRJ-1", "format": "xlsx", "status": "done", "boot": None}
            for i, (c, lk, h) in enumerate([("co1", "L1", 3), ("co1", "L1", 1), ("co1", "L2", 1), ("co2", "L1", 1),
                                             ("co1", "L1", 30)])]  # fmt: skip

    class Col:
        def find(self, q, _p=None):
            ok = [r for r in rows if r["company_id"] == q["company_id"] and r["oa_link"] == q["oa_link"]
                  and r["created_at_dt"] >= q["created_at_dt"]["$gte"]]  # fmt: skip
            return _Cur(ok)

    monkeypatch.setattr(BKS.db, "report_books", Col(), raising=False)
    got = asyncio.run(BKS.mine_all(LINK))
    assert [r["id"] for r in got] == ["b1", "b0"]
    assert sorted(BKS.status(got[0])) == ["bytes", "format", "id", "kind", "pages", "progress", "ready_at", "status"]


def test_the_file_routes_expose_content_disposition_only(monkeypatch):
    async def mine(i, link):
        return {"id": i, "format": "xlsx", "filename": "PRJ-1.xlsx", "status": "done"}

    async def data(j):
        return b"x"

    monkeypatch.setattr(BKS, "mine", mine)
    monkeypatch.setattr(BKS, "file_bytes", data)
    r = asyncio.run(OA.book_file("b1", D))
    assert r.headers["access-control-expose-headers"] == "Content-Disposition"
    assert r.headers["content-disposition"] == 'attachment; filename="PRJ-1.xlsx"'

    class Files:
        async def find_one(self, q, _p=None):
            return {"bytes": b"%PDF", "disposition": 'inline; filename="a.pdf"'}

    monkeypatch.setattr(DOCS.db, "oa_doc_files", Files(), raising=False)
    r = asyncio.run(DOCS.document_file("f1", D))
    assert r.headers["access-control-expose-headers"] == "Content-Disposition"
    assert set(r.headers) == {"cache-control", "content-disposition", "access-control-expose-headers", "content-length",
                              "content-type"}  # fmt: skip
