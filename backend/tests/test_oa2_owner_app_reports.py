"""phase-oa2 (REQ-1154…1170): the owner-app reports pipeline. Pure checks of the reshaping (filters, levels, cursor pages)
plus the routes on the private test server; the full journeys and the tie-out are tools/lab/oa2_lab.py / oa2_tieout.py."""

import pytest
import requests

from core.errors import ApiError
from services import owner_app_reports as OR
from tests.test_a3_status import API

OPTS = {
    "projects": [{"id": "p1"}, {"id": "p2"}],
    "towers": [{"id": "t1"}],
    "modes": [{"id": "UPI"}],
    "statuses": [{"id": "Active"}],
}


def test_live_group_and_levels_follow_the_registry():
    reg = OR.registry()
    assert list(reg) == [
        "FIN-1",
        "FIN-2",
        "FIN-3",
        "CUS-1",
        "INV-1",
        "PRJ-1",
        "SAL-1",
        "UNI-BOOK",
        "CASH-DAY",
        "HISTORY",
    ]
    for code, r in reg.items():
        assert r["id"] == code.lower() and list(OR.LEVELS[code]) == r["levels"], code


@pytest.mark.parametrize(
    "items, code",
    [([("nope", "1")], "BAD_FILTER"), ([("projects", "other-company")], "BAD_FILTER"), ([("modes", "UPI")], "BAD_FILTER"),
     ([("as_of", "2026/01/01")], "BAD_FILTER"), ([("level", "customer")], "BAD_FILTER"), ([("size", "101")], "BAD_FILTER"),
     ([("cursor", "garbage")], "BAD_FILTER"), ([("as_of", "2026-01-01"), ("as_of", "2026-01-02")], "BAD_FILTER")],
)  # fmt: skip
def test_unknown_or_foreign_filters_answer_bad_filter(items, code):
    with pytest.raises(ApiError) as e:
        OR.parse("PRJ-1", items, OPTS)  # PRJ-1 has no modes filter and no customer level
    assert e.value.status_code == 422 and e.value.code == code


def test_filters_level_cursor_and_size_parse():
    fd, lv, off, size = OR.parse("FIN-2", [("projects", "p1"), ("projects", "p2"), ("projects", "p1"), ("modes", "UPI"),
                                           ("from_date", "2026-10-01"), ("level", "flat"), ("cursor", OR.cursor("flat", 7)),
                                           ("size", "20")], OPTS)  # fmt: skip
    assert fd == {"projects": ["p1", "p2"], "modes": ["UPI"], "from_date": "2026-10-01"} and (lv, off, size) == (
        "flat",
        7,
        20,
    )
    with pytest.raises(ApiError):
        OR.parse("FIN-2", [("level", "tower"), ("cursor", OR.cursor("flat", 7))], OPTS)  # a cursor of another level


def _prepared(rows: int, row_bytes: int) -> dict:
    lists = {
        "rows": [{"i": i, "pad": "x" * row_bytes} for i in range(rows)],
        "towers": [{"t": 1}],
        "board.projects": [],
    }
    import orjson

    return {"head": {"totals": {"n": rows}, "board": {"legend": []}}, "lists": lists, "head_bytes": 40,
            "sizes": {k: [len(orjson.dumps(x)) for x in v] for k, v in lists.items()}, "as_of": "2026-12-01",
            "generated_at": "x", "t": 0, "checks": [], "ok": True}  # fmt: skip


def test_pages_stay_under_the_byte_budget_and_rebuild_the_whole_list():
    p, got, cur, n = _prepared(500, 1500), [], 0, 0
    while True:
        pg = OR.page("INV-1", p, {}, "flat", cur, 100)
        import orjson

        assert (
            len(orjson.dumps(pg)) <= OR.PAGE_BYTES and pg["data"]["totals"] == {"n": 500} and "towers" not in pg["data"]
        )
        got += pg["data"]["rows"]
        n += 1
        if not pg["page"]["next"]:
            break
        cur = OR.cursor_offset(pg["page"]["next"], "flat")[0]
    assert got == p["lists"]["rows"] and n > 5 and pg["page"]["total"] == 500
    assert OR.page("INV-1", p, {}, "flat", 0, 10)["page"]["size"] == 10
    assert OR.page("INV-1", p, {}, "project", 0, 100)["data"]["board"] == {"legend": [], "projects": []}


def test_health_needs_no_key_and_carries_no_business_data():
    r = requests.get(f"{API}/owner-app/v1/health", timeout=30)
    assert r.status_code == 200 and set(r.json()) == {"ok", "server_time", "min_app_version"} and r.json()["ok"] is True


def test_report_routes_need_a_device_key():
    for m, p in (("GET", "/catalog"), ("GET", "/reports/fin-1"), ("POST", "/unlock")):
        r = requests.request(m, f"{API}/owner-app/v1{p}", headers={"Authorization": "Bearer not-a-key"},
                             json={"pin": "123456"}, timeout=30)  # fmt: skip
        assert r.status_code == 401 and r.json()["code"] == "LINK_REVOKED", (p, r.text)


def test_report_health_runs_every_live_report_for_the_owner_side(admin_headers):
    r = requests.get(f"{API}/owner-app/admin/report-health", headers=admin_headers, timeout=300)
    assert r.status_code == 200, r.text
    rows = r.json()["reports"]
    assert [x["code"] for x in rows] == list(OR.LIVE) and all(
        x["ok"] and x["error"] is None and x["ms"] >= 0 for x in rows
    )
