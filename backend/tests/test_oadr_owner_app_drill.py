"""Phase OA-DR (REQ-1396…1400): drill tokens, the figure map and drill pages (the lab tie-out proves the rows)."""

import re
import time
from pathlib import Path

import orjson
import pytest
import requests

from core.errors import ApiError
from routers.powerful import DrillBody
from services import owner_app_drill as DR
from services import owner_app_reports as OR
from tests.test_a3_status import API

SECRET, DAY = "test-secret", "2026-12-11"
FE = Path(__file__).resolve().parents[2] / "frontend/src/pages/powerful"
SCREEN = {"FIN-1": "Fin1.jsx", "FIN-2": "Fin2.jsx", "FIN-3": "Fin3.jsx", "INV-1": "Inv.jsx", "PRJ-1": "Prj.jsx",
          "CUS-1": "Cus1.jsx", "SAL-1": "Sal.jsx"}  # fmt: skip


def _sign(link="L1", co="C1", code="FIN-1", fd=None, t=None):
    return DR.Signer(SECRET, link, co, code, fd or {}, DAY, time.time() if t is None else t)


def _refused(tok, link="L1", co="C1", code="FIN-1", day=DAY):
    with pytest.raises(ApiError) as e:
        DR.read(SECRET, tok, link, co, code, day)
    assert e.value.status_code == 422 and e.value.code == "BAD_DRILL"


def test_scope_is_the_seven_reports_with_a_website_drill():
    assert set(DR.DRILLS) == {"FIN-1", "FIN-2", "FIN-3", "INV-1", "PRJ-1", "CUS-1", "SAL-1"} <= set(OR.LIVE)
    assert not {"UNI-BOOK", "CASH-DAY", "HISTORY"} & set(DR.DRILLS)


@pytest.mark.parametrize("code", sorted(DR.DRILLS))
def test_every_target_is_a_website_drill_target_of_that_screen(code):
    src = (FE / SCREEN[code]).read_text()
    for by, did in [*DR.DRILLS[code]["figs"].values(), *DR.DRILLS[code]["rows"].values()]:
        DrillBody(by=by, id=did)  # the website route's own `by` rule
        assert f'"{by}"' in src, (code, by)


def test_a_token_reads_back_only_for_its_link_company_report_day_and_age():
    fd = {"projects": ["p1"], "as_of": "2026-06-30"}
    tok = _sign(fd=fd)("tower", "t1")
    assert DR.read(SECRET, tok, "L1", "C1", "FIN-1", DAY) == (fd, "tower", "t1")
    assert re.fullmatch(r"[A-Z2-7]+\.[A-Z2-7]+", tok)  # never a word: the P5 scans see no "p5"/"cash" in a token
    _refused(tok, link="L2")
    _refused(tok, co="C2")
    _refused(tok, code="FIN-3")
    _refused(tok, day="2026-12-12")
    _refused(_sign(t=time.time() - OR.MAX_AGE - 5)("all", None))
    body, mac = tok.split(".")
    _refused(body + "." + mac[:-1] + ("A" if mac[-1] != "A" else "B"))
    _refused(body[:-1] + ("A" if body[-1] != "A" else "B") + "." + mac)
    for junk in ("", "x", "a.b.c", "!!!.???", tok.replace(".", "")):
        _refused(junk)


def test_tag_puts_a_token_on_every_drillable_figure_and_never_changes_the_cached_answer():
    sign = _sign()
    data = {"totals": {"deal": 10, "due": 0, "refunds_owed": 5}, "towers": [{"tower_id": "t1"}, {"tower_id": None}],
            "projects": [{"project_id": "p1"}], "top_due": [{"booking_id": "b1"}]}  # fmt: skip
    before = orjson.dumps(data)
    out = DR.tag("FIN-1", data, sign)
    assert orjson.dumps(data) == before
    assert set(out["drill"]) == {"totals.deal", "totals.due", "totals.refunds_owed"}  # figures present only
    read = lambda t: DR.read(SECRET, t, "L1", "C1", "FIN-1", DAY)[1:]  # noqa: E731
    assert read(out["drill"]["totals.deal"]) == ("all", None)
    assert read(out["drill"]["totals.refunds_owed"]) == ("flow", "refund")
    assert read(out["towers"][0]["drill"]) == ("tower", "t1") and "drill" not in out["towers"][1]
    assert read(out["projects"][0]["drill"]) == ("project", "p1")
    assert "drill" not in out["top_due"][0]  # the website has no drill on that list
    assert DR.tag("UNI-BOOK", data, sign) is data


def test_nested_and_head_lists_are_tagged():
    out = DR.tag("FIN-2", {"totals": {"in_hand": 3}, "banks": [{"bank": "HDFC"}], "modes": [{"mode_code": "UPI"}]},
                 _sign(code="FIN-2"))  # fmt: skip
    rd = lambda t: DR.read(SECRET, t, "L1", "C1", "FIN-2", DAY)[1:]  # noqa: E731
    assert rd(out["drill"]["totals.in_hand"]) == ("kind", "In hand")
    assert rd(out["banks"][0]["drill"]) == ("bank", "HDFC") and rd(out["modes"][0]["drill"]) == ("mode", "UPI")


def test_drill_pages_keep_the_order_lose_nothing_and_stay_under_the_budget():
    rows = [{"booking_id": f"b{i}", "_d": {"title": "x" * (i % 900)}, "due": i} for i in range(700)]
    p = DR.prepare({"rows": rows, "count": len(rows)})
    assert p["columns"] == ["booking_id", "_d", "due"]
    got, off, n = [], 0, 0
    while True:
        pg = DR.page(p, off, OR.MAX_SIZE)
        assert len(pg["rows"]) <= OR.MAX_SIZE and len(orjson.dumps(pg)) <= 100_000 and pg["total"] == 700
        got += pg["rows"]
        n += 1
        if not pg["next_cursor"]:
            break
        off, _ = OR.cursor_offset(pg["next_cursor"], "drill")
    assert got == rows and n > 7
    with pytest.raises(ApiError):
        OR.cursor_offset(OR.cursor("company", 5), "drill")  # a report cursor is not a drill cursor
    one = DR.prepare({"rows": [{"big": "y" * 150_000}], "count": 1})
    assert len(DR.page(one, 0, 100)["rows"]) == 1  # at least one row per page


def test_the_report_window_counts_the_row_tokens():
    sign = _sign()
    lists = {"towers": [{"tower_id": f"t{i:035d}", "x": "y" * 300} for i in range(100)]}
    p = {"lists": lists, "sizes": {"towers": [len(orjson.dumps(r)) for r in lists["towers"]]}, "head_bytes": 100}
    extra = DR.row_extra("FIN-1", sign)
    assert extra["towers"] >= len(sign("tower", "t" * 36)) + 10
    flat, end = OR._window("FIN-1", dict(p), "tower", 0, 100, extra)
    tagged = DR.tag("FIN-1", {"towers": [lists["towers"][i] for _, i in flat[:end]]}, sign)
    assert len(orjson.dumps(tagged)) <= OR.PAGE_BYTES


def test_drill_route_needs_a_device_key():
    r = requests.get(f"{API}/owner-app/v1/reports/fin-1/drill", params={"d": "x"}, timeout=30)
    assert r.status_code == 401
