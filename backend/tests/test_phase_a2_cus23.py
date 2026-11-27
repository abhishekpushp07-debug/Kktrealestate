"""Phase A2 P3: CUS-2 Payment Behaviour Scorecard and CUS-3 Today's Collection Call List."""

import requests

from tests.conftest import BASE
from tests.test_phase_a1a_powerful import account_only_login
from tests.test_phase_a1b_r1_leak import _data_names, _walk

API = f"{BASE}/api"
NO_PROMISE = "Promise dates are not recorded yet"


def _run(h, code, f=None):
    r = requests.post(f"{API}/powerful/cus/{code}", json={"filters": f or {}}, headers=h, timeout=120)
    assert r.status_code == 200, r.text
    return r.json()


def test_cus2_scores_follow_the_fixed_bands_and_classic_behaviour(admin_headers):
    r = _run(admin_headers, "CUS-2")
    assert r["ties_ok"] and r["totals"]["broken_promises"] == NO_PROMISE
    for c in r["customers"]:
        p = c["on_time_pct"]
        want = (
            "Nothing due yet"
            if p is None
            else "A"
            if p >= 90
            else "B"
            if p >= 75
            else "C"
            if p >= 60
            else "D"
            if p >= 40
            else "E"
        )
        assert c["score"] == want
    classic = requests.get(f"{API}/reports/v3/payment-behaviour", params={"page_size": 500}, headers=admin_headers,
                           timeout=120)  # fmt: skip
    if classic.status_code == 200:
        cl = {x["customer_id"]: x for x in classic.json()["rows"]}
        for c in r["customers"]:
            if c["customer_id"] in cl:
                assert c["on_time_pct"] == cl[c["customer_id"]]["on_time_pct"], c["customer"]
                assert c["classic"] == cl[c["customer_id"]]["behaviour"] or c["on_time_pct"] is None
    assert len(r["trend"]) == 6


def test_cus3_bands_and_call_now_equals_fin3_overdue(admin_headers):
    for f in ({}, {"customer_type": ["Regular"]}):
        r = _run(admin_headers, "CUS-3", f)
        f3 = requests.post(f"{API}/powerful/fin/FIN-3", json={"filters": f}, headers=admin_headers, timeout=120).json()
        assert r["ties_ok"], [t for t in r["ties"] if not t["ok"]]
        assert r["totals"]["call_now_amount"] == f3["totals"]["overdue"]
        assert r["totals"]["missed_promises"] == NO_PROMISE
        order = [(["Call now", "This week", "Watch", "Later"].index(c["band"]), -c["overdue"]) for c in r["cards"]]
        assert order == sorted(order)
        for c in r["cards"]:
            assert (c["band"] == "Call now") == (c["overdue"] > 0)
            assert c["last_contact"] or c["contact_note"] == "No contact recorded"


def test_cus23_account_only_no_p5_and_same_overdue_rule():
    names = _data_names()
    with account_only_login() as h:
        bad: list = []
        for code in ("CUS-2", "CUS-3"):
            r = _run(h, code)
            assert r["account_only"] is True
            _walk(r, code, names, bad)
        f3 = requests.post(f"{API}/powerful/fin/FIN-3", json={"filters": {}}, headers=h, timeout=120).json()
        assert _run(h, "CUS-3")["totals"]["call_now_amount"] == f3["totals"]["overdue"]
        assert not bad, bad[:10]
