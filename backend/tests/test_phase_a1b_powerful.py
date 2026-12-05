"""Phase A1-b: FIN-2 Collections + FIN-3 Dues & Ageing, FIN-1 Refunds owed and As-of."""

import json
import time
import uuid
from datetime import timedelta

import requests

from services import clock
from tests.conftest import BASE
from tests.test_phase_a1a_powerful import _db

API = f"{BASE}/api"


def _run(h, code, filters=None):
    r = requests.post(f"{API}/powerful/fin/{code}", json={"filters": filters or {}}, headers=h, timeout=120)
    assert r.status_code == 200, r.text
    return r.json()


def _drill(h, code, by, id_=None, filters=None):
    body = {"filters": filters or {}, "by": by, "id": id_}
    return requests.post(f"{API}/powerful/fin/{code}/drill", json=body, headers=h, timeout=120).json()


def test_fin2_ties_and_equals_classic_bank_receipts(admin_headers):
    # calendar-independent (MC1a): both windows start before any receipt, so a cheque in hand is inside both sides'
    # windows — on the 1st of a month the default "this month" window left FIN-2's in-hand list empty (backlog.md)
    mid_prev = (clock.today().replace(day=1) - timedelta(days=16)).isoformat()
    for fr, to in (("2025-04-01", clock.today().isoformat()), ("2025-04-01", mid_prev)):
        f = {"from_date": fr, "to_date": to}
        r = _run(admin_headers, "FIN-2", f)
        assert r["ties_ok"], r["ties"]
        t = r["totals"]
        assert sum(d["amount"] for d in r["days"]) == t["collected"] == sum(x["amount"] for x in r["receipts"])
        c = requests.get(
            f"{API}/reports/bank-receipts",
            params={"from_date": r["from_date"], "to_date": r["to_date"]},
            headers=admin_headers,
            timeout=120,
        ).json()["totals"]
        assert sum(b["amount"] for b in r["banks"]) == c["total_paise"]
        assert t["cash"] == c["cash_mode_paise"] and t["collected"] == c["collections_paise"]
        assert t["in_hand"] == c["in_hand_paise"] and t["in_hand_n"] == c["in_hand_n"]
        ids = {x["id"] for x in r["receipts"] if x["kind"] == "Cleared"}
        assert not ids & {x["id"] for x in r["in_hand"] + r["bounced"]}


def _quiet(check, tries: int = 6):
    """Parallel tests write receipts and bills: a comparison of two reads is retried until no write fell between them."""
    for k in range(tries):
        try:
            return check()
        except AssertionError:
            if k == tries - 1:
                raise
            time.sleep(1)


def test_fin2_filters_and_drill(admin_headers):
    f = {"from_date": "2025-04-01", "to_date": clock.today().isoformat()}

    def check():
        full = _run(admin_headers, "FIN-2", f)
        m = full["modes"][0]
        one = _run(admin_headers, "FIN-2", f | {"modes": [m["mode_code"]]})
        assert one["totals"]["collected"] == m["amount"] and {x["mode_code"] for x in one["modes"]} == {m["mode_code"]}
        d = _drill(admin_headers, "FIN-2", "mode", m["mode_code"], f)
        assert sum(x["amount"] for x in d["rows"]) == m["amount"]
        day = full["days"][-1]
        assert sum(x["amount"] for x in _drill(admin_headers, "FIN-2", "day", day["day"], f)["rows"]) == day["amount"]
        only = _run(admin_headers, "FIN-2", f | {"clearing": ["In hand"]})
        assert only["totals"]["collected"] == 0 and only["totals"]["in_hand"] == full["totals"]["in_hand"]

    _quiet(check)


def test_fin3_total_due_equals_fin1_and_bands_drill(admin_headers):
    def check():
        r3, r1 = _run(admin_headers, "FIN-3"), _run(admin_headers, "FIN-1")
        assert r3["ties_ok"], r3["ties"]
        assert r3["totals"]["due"] == r1["totals"]["due"]
        assert sum(b["amount"] for b in r3["bands"]) == r3["totals"]["gross"]
        for b in r3["bands"]:
            if b["amount"]:
                rows = _drill(admin_headers, "FIN-3", "band", b["band"])["rows"]
                assert sum(x["open"] for x in rows) == b["amount"] and all(x["band"] == b["band"] for x in rows)
        x = r3["debtors"][0]
        assert {"oldest_bill", "oldest_age", "last_payment", "next_due", "phone", "agreement"} <= set(x)
        assert sum(c["due"] for c in r3["customers"]) == r3["totals"]["due"]
        assert len(r3["trend"]) == 6 and r3["trend"][-1]["due"] == r3["totals"]["gross"]

    _quiet(check)


def test_as_of_past_day_ties_and_fin3_matches_fin1(admin_headers):
    for day in ("2026-03-31", "2025-09-30"):
        r1 = _run(admin_headers, "FIN-1", {"as_of": day})
        r3 = _run(admin_headers, "FIN-3", {"as_of": day})
        assert r1["ties_ok"] and r3["ties_ok"], (r1["ties"], r3["ties"])
        assert r1["as_of"] == r3["as_of"] == day and r3["totals"]["due"] == r1["totals"]["due"]
    now = _run(admin_headers, "FIN-1")["totals"]
    old = _run(admin_headers, "FIN-1", {"as_of": "2025-09-30"})["totals"]
    assert old["billed"] <= now["billed"] and old["n"] <= now["n"]


def test_fin1_refunds_owed_matches_classic_cancelled_report(admin_headers):
    t = _run(admin_headers, "FIN-1")["totals"]
    c = requests.get(f"{API}/reports/v3/cancelled-customers", headers=admin_headers, timeout=60).json()["totals"]
    assert t["refunds_owed"] == c["refund_pending"]


def _booking_view(h, bid: str) -> tuple[int, int, int]:
    """(FIN-1 received, FIN-1 due, FIN-3 due) of one booking: only writes to this booking move them."""
    f1 = next(x for x in _drill(h, "FIN-1", "all")["rows"] if x["booking_id"] == bid)
    f3 = next((x for x in _run(h, "FIN-3")["debtors"] if x["booking_id"] == bid), {"due": 0})
    return f1["received"], f1["due"], f3["due"]


def test_a_receipt_shows_at_once_in_fin1_fin2_fin3(admin_headers):
    acc = {b["id"] for b in _db().bookings.find({"summary.account_due_paise": {"$gte": 500000}}, {"id": 1})}
    owing = [x for x in _drill(admin_headers, "FIN-1", "all")["rows"] if x["booking_id"] in acc]
    bid = owing[-1]["booking_id"]  # JRN-420: its Account share owes, so an Account receipt lowers the per-share due
    before = _booking_view(admin_headers, bid)
    modes = requests.get(f"{API}/catalogues", headers=admin_headers, timeout=30).json()["types"]["payment_modes"]
    upi = next(m for m in modes if m.get("code") == "UPI")
    bank = requests.get(f"{API}/master/bank-accounts", headers=admin_headers, timeout=30).json()["items"][0]["id"]
    pay = {"booking_id": bid, "against": "FLAT_VALUE", "payment_category": "Account", "amount": 1234}
    pay |= {"payment_date": clock.today().isoformat(), "payment_mode_id": upi["id"], "bank_account_id": bank}
    pay["instrument"] = {"number": f"A1B{uuid.uuid4().hex[:8]}"}
    h = {**admin_headers, "Idempotency-Key": str(uuid.uuid4())}
    r = requests.post(f"{API}/payments", headers=h, json=pay, timeout=60)
    assert r.status_code in (200, 201), r.text
    pid = (r.json().get("payment") or r.json()).get("id")
    after = _booking_view(admin_headers, bid)  # no wait: the next read already shows it
    assert after[0] - before[0] == 123400 and before[1] - after[1] == 123400 and before[2] - after[2] == 123400
    got = [x for x in _run(admin_headers, "FIN-2")["receipts"] if x["id"] == pid]
    assert [x["amount"] for x in got] == [123400]
    assert all(_run(admin_headers, c)["ties_ok"] for c in ("FIN-1", "FIN-2", "FIN-3"))


def test_fin2_fin3_account_only_have_no_p5(admin_headers):
    from tests.test_phase_a1a_powerful import account_only_login

    with account_only_login() as h:
        f = {"from_date": "2025-04-01", "to_date": clock.today().isoformat()}
        r2, r3 = _run(h, "FIN-2", f), _run(h, "FIN-3")
        full2, full3 = _run(admin_headers, "FIN-2", f), _run(admin_headers, "FIN-3")
        for r in (r2, r3):
            s = json.dumps(r)
            i = max(s.find('"share": "P5"'), s.find('"p5"'), s.find('"P5 mode"'))
            assert r["account_only"] and i < 0 and r["ties_ok"], (r["code"], s[max(i - 200, 0) : i + 60], r["ties"])
        assert r2["totals"]["collected"] < full2["totals"]["collected"]
        assert r3["totals"]["due"] == _run(h, "FIN-1")["totals"]["due"] < full3["totals"]["due"]
        assert '"share": "P5"' not in json.dumps(_drill(h, "FIN-3", "all"))
