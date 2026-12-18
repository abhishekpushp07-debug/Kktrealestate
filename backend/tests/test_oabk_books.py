"""Phase OA-BK (REQ-1471…1477): owner-app books. Pure checks of the rights, filters and phone binding plus the routes on
the private test server; the journeys, same-book tie-out and P5 scan are tools/lab/oabk_lab.py."""

import asyncio
from datetime import UTC, datetime, timedelta

import pytest
import requests

from core.errors import ApiError
from routers import owner_app_books as BKS
from routers import powerful as PW
from tests.test_a3_status import API
from tools.owner_app_docs import registry

P5 = "reports.cash_vs_account.view"
UNI = "reports.universal.view"
REG = registry()


def _wu(*perms):
    return {"id": "u1", "company_id": "c1", "permissions": list(perms), "project_scope": ["*"]}


def test_universal_book_needs_the_universal_right_and_p5_history_its_export_right():
    assert BKS.may_make(_wu(UNI, P5), "UNI-BOOK")
    assert not BKS.may_make(_wu(UNI), "UNI-BOOK")  # UB5: no P5, no book
    assert not BKS.may_make(_wu(P5), "UNI-BOOK")
    assert BKS.may_make(_wu("admin.history.export"), "HISTORY")
    assert not BKS.may_make(
        _wu("admin.history.view"), "HISTORY"
    )  # viewing is not exporting (the website's EXPORT gate)


@pytest.mark.parametrize("code", sorted(PW.BUILDERS))
def test_every_powerful_book_follows_the_website_report_gate(code):
    for perms in ([], ["reports.fin.view"], ["reports.cus.view", P5], [UNI]):
        assert BKS.may_make(_wu(*perms), code) == PW._may(_wu(*perms), code)


def test_kinds_offer_every_contract_report_but_never_cash_day():
    everyone = _wu(UNI, P5, "admin.history.export", "finance.roznamcha.view", *PW.all_view_codes())
    got = {k["code"] for k in BKS.kinds(everyone, REG)}
    assert got == {r["id"] for r in REG} - {"CASH-DAY"} and len(got) == 32
    k = next(k for k in BKS.kinds(everyone, REG) if k["code"] == "FIN-2")
    assert k["formats"] == ["pdf", "xlsx"] and "modes" in k["filters"] and k["dates"] == ["from_date", "to_date"]
    account_only = {k["code"] for k in BKS.kinds(_wu(UNI, "reports.fin.view"), REG)}
    assert "UNI-BOOK" not in account_only and "HISTORY" not in account_only


SPEC = {"filters": ["projects", "towers", "sources"], "dates": ["as_of"]}
OPTS = {"projects": [{"id": "p1"}, {"id": "p2"}], "towers": [{"id": "t1"}]}


def test_book_filters_parse_like_the_report_filters():
    assert BKS.parse(SPEC, {"projects": ["p1", "p1", "p2"], "towers": "t1", "as_of": "2026-06-30"}, OPTS) == {
        "projects": ["p1", "p2"], "towers": ["t1"], "as_of": "2026-06-30"}  # fmt: skip
    assert BKS.parse(SPEC, {"sources": ["Walk-in"], "projects": []}, OPTS) == {"sources": ["Walk-in"]}
    for bad in ({"level": "tower"}, {"cursor": "x"}, {"projects": ["p9"]}, {"projects": [1]}, {"as_of": "30-06-2026"},
                {"as_of": ["2026-06-30"]}, {"towers": {"id": "t1"}}, {"projects": ["x" * 101]}):  # fmt: skip
        with pytest.raises(ApiError) as e:
            BKS.parse(SPEC, bad, OPTS)
        assert e.value.status_code == 422 and e.value.code == "BAD_FILTER", bad


def test_history_book_filters_become_the_website_export_filters():
    fd = {"people": ["a", "b"], "kinds": ["edit"], "projects": ["p1"], "date_from": "2026-12-01"}
    assert BKS.history_filters(fd) == {"people": "a,b", "kinds": "edit", "project_id": "p1", "date_from": "2026-12-01"}
    with pytest.raises(ApiError):
        BKS.history_filters({"towers": ["t1", "t2"]})


class _Cur:
    def __init__(self, rows):
        self.rows = rows

    def sort(self, *_):
        return self

    def __aiter__(self):
        async def gen():
            for r in self.rows:
                yield r

        return gen()


class _Col:
    def __init__(self, rows):
        self.rows = rows

    async def find_one(self, q, _proj=None):
        return next((dict(r) for r in self.rows if all(r.get(k) == v for k, v in q.items())), None)

    def find(self, q, *_):
        return _Cur([r for r in self.rows if all(r.get(k) == v for k, v in q.items())])


def _store(monkeypatch, made: datetime, chunks=(b"abc", b"de"), size=5):
    job = {"id": "b1", "company_id": "c1", "oa": True, "oa_link": "L1", "code": "FIN-1", "format": "pdf",
           "status": "done", "bytes": size, "created_at_dt": made, "boot": "x"}  # fmt: skip
    fake = type("D", (), {"report_books": _Col([job]),
                          "report_book_chunks": _Col([{"book_id": "b1", "n": i, "data": c} for i, c in enumerate(chunks)])})  # fmt: skip
    monkeypatch.setattr(BKS, "db", fake)


def _fetch(book_id="b1", link="L1", company="c1"):
    async def go():
        j = await BKS.mine(book_id, {"id": link, "company_id": company})
        return j and await BKS.file_bytes(j)

    return asyncio.run(go())


def test_a_book_file_is_only_for_its_own_phone_link_company_and_retention(monkeypatch):
    now = datetime.now(UTC)
    _store(monkeypatch, now - timedelta(hours=1))
    assert _fetch() == b"abcde"
    assert _fetch(link="L2") is None  # another phone
    assert _fetch(company="c2") is None  # another company
    assert _fetch(book_id="b2") is None
    _store(monkeypatch, now - timedelta(hours=25))
    assert _fetch() is None  # past the website's 24 h even if the TTL monitor has not run yet
    _store(monkeypatch, now, chunks=(b"abc",))
    assert _fetch() is None  # a chunk already gone: never a cut file


def test_status_says_building_ready_or_failed():
    now = datetime.now(UTC)
    j = {
        "id": "b1",
        "code": "UNI-BOOK",
        "format": "xlsx",
        "status": "running",
        "boot": BKS.UR.BOOT,
        "created_at_dt": now,
    }
    assert BKS.status(j)["status"] == "building"
    assert BKS.status(j | {"boot": "old", "created_at_dt": now - timedelta(hours=1)})["status"] == "failed"
    done = BKS.status(j | {"status": "done", "pages": 3, "bytes": 9, "ready_at": "t"})
    assert done == {"id": "b1", "kind": "uni-book", "format": "xlsx", "status": "ready", "progress": 0, "pages": 3,
                    "bytes": 9, "ready_at": "t"}  # fmt: skip
    assert BKS.status(j | {"status": "stopped"})["status"] == "failed"


@pytest.mark.parametrize(
    "method,path",
    [("get", "/books/kinds"), ("post", "/books"), ("get", "/books/x"), ("get", "/books/x/file")],
)
def test_book_routes_need_a_device_key(method, path):
    r = getattr(requests, method)(f"{API}/owner-app/v1{path}", json={"kind": "fin-1", "format": "pdf"}, timeout=30)
    assert r.status_code == 401 and r.json()["code"] == "LINK_REVOKED"
