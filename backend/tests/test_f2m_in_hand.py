"""phase-f2m (REQ-1327…1329, JRN-779): FIN-2 Cheques in hand = every uncleared, unbounced cheque at the period end,
whatever its date — the same figure as the classic Bank receipts report."""

import os
import uuid
from datetime import date, timedelta

import requests

API = f"{os.environ['REACT_APP_BACKEND_URL']}/api"


def _call(h, method, path, body=None):
    r = requests.request(
        method, f"{API}{path}", headers={**h, "Idempotency-Key": uuid.uuid4().hex}, json=body, timeout=120
    )
    assert r.status_code in (200, 201), f"{path} {r.status_code} {r.text[:300]}"
    return r.json()


def _old_cheque(h) -> str:
    """A cheque dated before this month's 1st, still in hand (not cleared, not bounced)."""
    from tests.flat_claims import own_flats

    first = date.today().replace(day=1)
    f = own_flats(API, h, 1)[0]
    cust = _call(h, "POST", "/customers", {"full_name": "QA F2M", "phone": f"9{uuid.uuid4().int % 10**9:09d}"})
    plans = _call(h, "GET", f"/projects/{f['project_id']}/blocks/{f['block_id']}/payment-plans")["items"]
    bk = _call(h, "POST", "/bookings", {"flat_id": f["id"], "customer_id": cust["id"], "agreement_value": f["price"],
               "cash_agreed": 0, "account_agreed": f["price"], "payment_plan_id": plans[0]["id"],
               "booking_date": (first - timedelta(days=10)).isoformat(), "other_charges": []})  # fmt: skip
    modes = {m["code"]: m["id"] for m in _call(h, "GET", "/master/payment-modes")["items"]}
    bank = _call(h, "GET", "/master/bank-accounts")["items"][0]
    day = (first - timedelta(days=3)).isoformat()
    p = _call(h, "POST", "/payments", {"booking_id": bk["id"], "payment_category": "Account", "amount": 12345,
              "payment_date": day, "payment_mode_id": modes["CHEQUE"], "bank_account_id": bank["id"],
              "instrument": {"number": f"F2M{uuid.uuid4().int % 10**6:06d}", "date": day, "bank_name": "Test Bank"}})  # fmt: skip
    assert p["status"] == "Pending", p["status"]
    return p["id"]


def test_fin2_in_hand_counts_older_cheques_and_equals_classic(admin_headers):
    pid = _old_cheque(admin_headers)
    today = date.today()
    for fr in (today.replace(day=1), today):  # the default "this month" window, and a one-day window
        f = {"from_date": fr.isoformat(), "to_date": today.isoformat()}
        r = _call(admin_headers, "POST", "/powerful/fin/FIN-2", {"filters": f})
        c = requests.get(f"{API}/reports/bank-receipts", params=f, headers=admin_headers, timeout=120).json()["totals"]
        assert pid in {x["id"] for x in r["in_hand"]}, f"older cheque missing from FIN-2 in hand ({fr})"
        t = r["totals"]
        assert (t["in_hand"], t["in_hand_n"]) == (c["in_hand_paise"], c["in_hand_n"]), (fr, t, c)
        assert r["ties_ok"], r["ties"]
