"""phase-oa3a (REQ-1330…1336): the 5 reports added to the owner app — registry, filters and HISTORY's cursor chain.
Pure checks; the figure-for-figure tie-out against the website is tools/lab/oa3a_tieout.py."""

import orjson
import pytest

from core.errors import ApiError
from services import owner_app_reports as OR


def test_the_oa3a_reports_are_live_with_the_spec_levels():
    reg = OR.registry()
    for code in ("CUS-1", "SAL-1", "UNI-BOOK", "CASH-DAY", "HISTORY"):
        assert code in OR.LIVE and list(OR.LEVELS[code]) == reg[code]["levels"], code
    assert reg["CASH-DAY"]["filters"] == [] and reg["CASH-DAY"]["dates"] == ["date_from", "date_to"]
    assert "entity_types" not in reg["HISTORY"]["filters"]


@pytest.mark.parametrize(
    "code,items",
    [
        ("CASH-DAY", [("projects", "p1")]),
        ("CASH-DAY", [("modes", "UPI")]),
        ("UNI-BOOK", [("statuses", "Active")]),
        ("UNI-BOOK", [("customers", "c1")]),
        ("HISTORY", [("entity_types", "booking")]),
    ],
)
def test_filters_the_website_does_not_take_answer_bad_filter(code, items):
    with pytest.raises(ApiError) as e:
        OR.parse(code, items, {"projects": [{"id": "p1"}], "modes": [{"id": "UPI"}], "statuses": [{"id": "Active"}]})
    assert e.value.status_code == 422 and e.value.code == "BAD_FILTER"


def _history(rows: int, web_next: str | None) -> dict:
    items = [{"id": f"r{i}", "created_at": "2026-12-09T10:00:00", "pad": "x" * 900} for i in range(rows)]
    return {"head": {"next_cursor": web_next}, "lists": {"items": items}, "head_bytes": 30,
            "sizes": {"items": [len(orjson.dumps(x)) for x in items]}, "as_of": None, "generated_at": "x", "t": 0,
            "checks": [], "ok": True}  # fmt: skip


def test_history_pages_run_through_the_websites_own_next_page():
    p = _history(100, "WEBCUR2")  # one website page of 100 rows, bigger than one app page
    seen, cur, fd = [], None, {}
    while True:
        pg = OR.page("HISTORY", p, fd, "company", OR.cursor_offset(cur, "company")[0] if cur else 0, 100)
        seen += [r["id"] for r in pg["data"]["items"]]
        cur = pg["page"]["next"]
        fd2, _, off, _ = OR.parse("HISTORY", [("cursor", cur)], {})
        if fd2.get("after") == "WEBCUR2":  # this website page is done → the next one, from its first row
            assert off == 0 and "after" not in pg["filters_applied"]
            break
        fd = fd2
    assert seen == [f"r{i}" for i in range(100)]  # each row once, in the website's order
    last = OR.page("HISTORY", _history(3, None), {"after": "WEBCUR2"}, "company", 0, 100)
    assert last["page"]["next"] is None and last["filters_applied"] == {}


def test_a_website_cursor_is_refused_on_other_reports():
    with pytest.raises(ApiError) as e:
        OR.parse("FIN-1", [("cursor", OR.cursor("company", 0, "WEBCUR"))], {})
    assert e.value.status_code == 422


def test_cus1_pages_customers_and_never_carries_the_booking_items():
    out = {"code": "CUS-1", "account_only": True, "totals": {"due": 5}, "blocks": [{"block": "Regular"}],
           "customers": [{"id": f"c{i}", "pad": "x" * 2000} for i in range(60)], "ties": [], "ties_ok": True}  # fmt: skip
    sh = OR.shape("CUS-1", out)
    assert set(sh["lists"]) == {"blocks", "customers"} and "customers" not in sh["head"] and "items" not in sh["head"]
    seen, off = [], 0
    while True:
        pg = OR.page("CUS-1", sh, {}, "customer", off, 100)
        seen += [c["id"] for c in pg["data"]["customers"]]
        if not pg["page"]["next"]:
            break
        off = OR.cursor_offset(pg["page"]["next"], "customer")[0]
    assert seen == [f"c{i}" for i in range(60)]
