"""Phase BKA3d (P11): bookings read on the owner app. Route-level rules here (a linked phone, the website route's own
right, parts that never change the answer, the OA-DR booking_id); the lab (tools/lab/bka3d_lab.py) proves every
booking's answers equal the website's for each person, sizes, scope and the lock."""

import asyncio
import json
from pathlib import Path

import orjson
import pytest
import requests

from core.errors import ApiError
from routers import owner_app_booking_read as R
from services import owner_app_drill as DR
from tests.test_a3_status import API

S = "/owner-app/v1/sales/bookings"
SUB = [
    "",
    "/demands",
    "/actions",
    "/plan-timeline",
    "/ledger",
    "/cash-band",
    "/bundle",
    "/cancellation-preview",
    "/refunds",
]
ROUTES = [S] + [S + "/b1" + x for x in SUB]


@pytest.mark.parametrize("path", ROUTES)
def test_every_bookings_read_route_needs_a_linked_phone(path):
    r = requests.get(f"{API}{path}", timeout=30)
    assert r.status_code == 401 and r.json()["code"] == "LINK_REVOKED"


def test_the_routes_are_in_the_owner_app_openapi():
    spec = requests.get(f"{API}/openapi.json", timeout=60).json()["paths"]
    for p in ROUTES:
        assert spec["/api" + p.replace("/b1", "/{booking_id}")]["get"]["tags"] == ["owner-app"], p


class Asked(Exception):
    pass


@pytest.mark.parametrize("sub", SUB)
def test_each_route_asks_the_website_routes_own_right(monkeypatch, sub):
    """The right each wrapper checks = the website route's require() (security/permission_matrix.json)."""
    matrix = json.loads((Path(__file__).parents[1] / "security" / "permission_matrix.json").read_text())
    web = {"/demands": ""}.get(sub, sub)  # the demands table is the detail's
    want = matrix["GET /api/bookings/{booking_id}" + web]
    seen = []

    def need(wu, *codes):
        seen.extend(codes)
        raise Asked

    monkeypatch.setattr(R, "need", need)
    fn = {"": R.detail, "/demands": R.demands, "/actions": R.actions, "/plan-timeline": R.plan_timeline,
          "/ledger": R.ledger, "/cash-band": R.cash_band, "/bundle": R.bundle,
          "/cancellation-preview": R.cancellation_preview, "/refunds": R.refunds}[sub]  # fmt: skip
    with pytest.raises(Asked):
        asyncio.run(fn("b1", d=({}, {"id": "u", "permissions": []})))
    assert seen == want


def test_the_list_asks_the_website_lists_right(monkeypatch):
    seen = []
    monkeypatch.setattr(R, "need", lambda wu, *c: (seen.extend(c), (_ for _ in ()).throw(Asked)))
    with pytest.raises(Asked):
        asyncio.run(R.list_bookings(d=({}, {"id": "u", "permissions": []}), page=1, page_size=20, search=None,
                                    sort="name", cursor=None, limit=None, project_id=None, block_id=None, status=None,
                                    customer_id=None, date_from=None, date_to=None, view="full", part=None))  # fmt: skip
    assert seen == ["sales.booking.view"]


def _big():
    row = lambda i, n: {"seq": i, "note": "x" * n}  # noqa: E731
    return {"booking": {"id": "b1", "summary": {"due_paise": 123}}, "rows": [row(i, 900 + i % 7 * 300) for i in range(400)],
            "total": 400, "tail": {"k": [1, 2]}}  # fmt: skip


def _join(res, paths, level):
    out, cur, n = None, None, 0
    while True:
        p = R.parts(res, paths, cur, level)
        assert len(orjson.dumps(p)) <= R.MAX_BYTES
        n += 1
        head = {k: v for k, v in R._put(p, paths[0], []).items() if k != "next_part"}
        if out is None:
            out, head0 = p, head
        else:
            assert head == head0  # every part: the whole answer's other keys (totals never change)
            out = R._put(out, paths[0], R._get(out, paths[0]) + R._get(p, paths[0]))
        cur = p["next_part"]
        if cur is None:
            return {k: v for k, v in out.items() if k != "next_part"}, n


def test_parts_joined_are_the_whole_answer_byte_for_byte():
    res = _big()
    joined, n = _join(res, ("rows",), "ledger")
    assert n > 1 and orjson.dumps(joined) == orjson.dumps(res)


def test_parts_of_nested_lists_and_an_item_bigger_than_a_part():
    res = {"booking": {"demands": [{"a": "y" * 70_000}], "payments": [{"p": i} for i in range(5)]}, "x": 1}
    p1 = R.parts(res, ("booking.demands", "booking.payments"), None, "bundle")
    assert p1["booking"]["demands"] == res["booking"]["demands"] and p1["booking"]["payments"] == []  # one at least
    p2 = R.parts(res, ("booking.demands", "booking.payments"), p1["next_part"], "bundle")
    assert p2["booking"]["demands"] == [] and p2["booking"]["payments"] == res["booking"]["payments"]
    assert p2["next_part"] is None and p2["x"] == 1


def test_a_part_cursor_of_another_answer_kind_is_refused():
    res = _big()
    nxt = R.parts(res, ("rows",), None, "ledger")["next_part"]
    with pytest.raises(ApiError) as e:
        R.parts(res, ("items",), nxt, "bookings")
    assert e.value.status_code == 422


class Bookings:
    def __init__(self, docs):
        self.docs = docs

    def find(self, q, proj):
        nos = set(q["booking_number"]["$in"])
        docs = [d for d in self.docs if d["company_id"] == q["company_id"] and d["booking_number"] in nos]

        async def gen():
            for d in docs:
                yield {"id": d["id"], "booking_number": d["booking_number"]}

        return gen()


def test_drill_rows_naming_a_booking_get_its_id_last_and_nothing_else_changes(monkeypatch):
    import db as dbm

    monkeypatch.setattr(dbm.db, "bookings", Bookings([{"id": "B1", "booking_number": "BK-1", "company_id": "c"},
                                                      {"id": "X", "booking_number": "BK-2", "company_id": "other"}]),
                        raising=False)  # fmt: skip
    rows = [
        {"flat": "A-1", "booking_number": "BK-1", "due": 5},
        {"flat": "A-2", "booking_number": None},
        {"flat": "A-3", "booking_number": "BK-2"},
        {"booking_id": "Z", "booking_number": "BK-1"},
    ]
    before = orjson.dumps(rows)
    out = asyncio.run(DR.with_booking_ids({"rows": rows, "count": 4}, "c"))
    assert orjson.dumps(rows) == before  # the website's rows are not changed in place
    assert (
        list(out["rows"][0]) == ["flat", "booking_number", "due", "booking_id"] and out["rows"][0]["booking_id"] == "B1"
    )
    assert out["rows"][1:] == rows[1:]  # no booking, another company's number, an existing booking_id: as they were
    assert orjson.dumps({k: v for k, v in out["rows"][0].items() if k != "booking_id"}) == orjson.dumps(rows[0])
    assert out["count"] == 4
