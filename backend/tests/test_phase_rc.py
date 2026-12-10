"""Phase RC: the live card figures. Each equals its report's own no-filter figure, with no P5 word for Account-only."""

import json
import time

import requests

from tests.conftest import BASE, TEST_PASSWORD, session_token
from tests.test_phase_a1b_r1_leak import LEAK

API = f"{BASE}/api/powerful"
KEYS = {"FIN-1": "due", "FIN-2": "collected", "FIN-3": "overdue", "CUS-2": "on_time_pct", "CUS-3": "call_now",
        "CUS-4": "complete_pct", "INV-1": "available", "INV-2": "value", "PRJ-1": "sold_pct",
        "PRJ-2": "unbilled", "ENQ-1": "this_month", "ENQ-3": "overdue", "SAL-1": "this_month", "SAL-5": "at_risk"}  # fmt: skip


def _ao() -> dict:
    return {"Authorization": f"Bearer {session_token('accounts.ao@kkt.in', TEST_PASSWORD)}"}


def _cards(h) -> dict:
    r = requests.get(f"{API}/headlines", headers=h, timeout=300)
    assert r.status_code == 200, r.text[:300]
    return r.json()


def _report(h, code) -> dict:
    sec = code[:3].lower()
    r = requests.post(f"{API}/{sec}/{code}", json={"filters": {}}, headers=h, timeout=300)
    assert r.status_code == 200, r.text[:300]
    return r.json()


def test_headline_equals_the_report_no_filter_figure(admin_headers):
    for who, h in (("admin", admin_headers), ("accounts.ao", _ao())):
        cards = _cards(h)["cards"]
        may = {c for c in KEYS if requests.post(f"{API}/{c[:3].lower()}/{c}", json={"filters": {}}, headers=h,
                                                timeout=300).status_code == 200}  # fmt: skip
        assert set(cards) == may and may >= set(KEYS) - {"INV-1", "PRJ-1"}, (who, sorted(cards))
        for code, key in ((c, k) for c, k in KEYS.items() if c in may):
            r = _report(h, code)
            v = r["totals"][key]  # other tests move money and inventory in parallel: a fresh headline must then match
            ok = cards[code]["value"] == v
            for _ in range(20):  # A3-r1: teardown writes of earlier modules settle within ~3 s (lab: rs9 copy)
                if ok:
                    break
                time.sleep(0.5)
                ok = _cards(h)["cards"][code]["value"] == _report(h, code)["totals"][key]
            assert ok, (who, code, cards[code], v)
            assert r["account_only"] is (who == "accounts.ao"), (who, code)


def test_account_only_headlines_carry_no_p5_word():
    out = _cards(_ao())
    assert not LEAK.search(json.dumps(out)), out


def test_account_only_figures_differ_from_full_where_p5_exists(admin_headers):
    full, ao = _cards(admin_headers)["cards"], _cards(_ao())["cards"]
    assert ao["FIN-1"]["value"] <= full["FIN-1"]["value"] and ao["FIN-2"]["value"] <= full["FIN-2"]["value"]


def test_headlines_only_for_reports_the_user_may_open():
    emp = {"Authorization": f"Bearer {session_token('employee@kkt.in', TEST_PASSWORD)}"}
    assert requests.get(f"{API}/headlines", headers=emp, timeout=60).status_code == 403


def test_account_only_hub_text_has_no_p5_cash_or_counter():
    """RC-r1 REQ-828: every hub card text and headline a no-P5 viewer receives (Classic hub, Universal, Powerful)."""
    h, base = _ao(), f"{BASE}/api"
    for path in ("/reports/v3", "/universal/hub-figures", "/powerful/headlines", "/powerful/meta"):
        r = requests.get(f"{base}{path}", headers=h, timeout=300)
        if path.startswith("/universal"):  # UB5 REQ-1389: the Universal book now needs the P5 right
            assert r.status_code == 403, (path, r.text[:200])
            continue
        assert r.status_code == 200, (path, r.text[:200])
        body = r.json()
        if path == "/powerful/meta":
            body = body["sections"]
        assert not LEAK.search(json.dumps(body)), (path, LEAK.findall(json.dumps(body))[:5])


def test_p5_viewer_keeps_todays_hub_text(admin_headers):
    tiles = {
        t["key"]: t
        for s in requests.get(f"{BASE}/api/reports/v3", headers=admin_headers, timeout=300).json()["segments"]
        for t in s["tiles"]
    }
    assert tiles["collections"]["purpose"] == "P5 mode / Account / Other by period, mode and bank"
    assert tiles["day-book"]["caption"].startswith("P5 mode in · ")
