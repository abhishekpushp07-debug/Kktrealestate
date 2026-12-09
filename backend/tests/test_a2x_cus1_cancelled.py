"""phase-A2X (REQ-1351/1352, JRN-789/790): a customer with one active booking and one cancelled booking that kept
₹20,000. CUS-1 is live bookings by default (REQ-759), so its billed = drill = statement − ₹20,000; with Statuses =
Live + Cancelled, CUS-1 billed = the statement."""

import uuid
from datetime import date

import pytest
import requests

from services.definitions import LIVE_BOOKING_STATUSES
from tests.conftest import BASE
from tests.flat_claims import own_flats

API = f"{BASE}/api"
KEPT = 2_000_000  # ₹20,000 in paise


def call(h, method, path, body=None):
    r = requests.request(
        method, f"{API}{path}", headers={**h, "Idempotency-Key": uuid.uuid4().hex}, json=body, timeout=120
    )
    assert r.status_code in (200, 201), (path, r.status_code, r.text[:400])
    return r.json()


@pytest.fixture(scope="module")
def kept(admin_headers):
    h = admin_headers
    cust = call(h, "POST", "/customers", {"full_name": "QA A2X Kept", "phone": f"9{uuid.uuid4().int % 10**9:09d}"})
    cash = next(m for m in call(h, "GET", "/master/payment-modes")["items"] if m["code"] == "CASH")
    bks = []
    for f in own_flats(API, h, 2):
        price = call(h, "GET", f"/flats/{f['id']}").get("price") or 5000000
        cash_agreed = round(price * 0.6, 2)
        bks.append(call(h, "POST", "/bookings", {"flat_id": f["id"], "customer_id": cust["id"], "agreement_value": price,
                                                 "cash_agreed": cash_agreed, "account_agreed": round(price - cash_agreed, 2),
                                                 "booking_date": date.today().isoformat(), "remarks": "A2X"}))  # fmt: skip
    gone = bks[1]
    call(h, "POST", "/payments", {"booking_id": gone["id"], "payment_category": "Cash", "amount": 20000,
                                  "payment_mode_id": cash["id"], "payment_date": date.today().isoformat(), "remarks": "A2X"})  # fmt: skip
    c = call(h, "POST", f"/bookings/{gone['id']}/cancel", {"reason": "A2X forfeit", "deduction": 20000})
    assert c["refund"]["kind"] == "forfeiture", c["refund"]
    return {"customer": cust["id"], "active": bks[0]["id"], "cancelled": gone["id"]}


def _row(h, cid, statuses=None):
    f = {"statuses": statuses} if statuses else {}
    out = call(h, "POST", "/powerful/cus/CUS-1", {"filters": f})
    return next(x for x in out["customers"] if x["customer_id"] == cid)


def test_default_cus1_leaves_the_cancelled_bookings_kept_money_out(admin_headers, kept):
    h, cid = admin_headers, kept["customer"]
    row = _row(h, cid)
    assert {b["booking_id"] for b in row["bookings"]} == {kept["active"]}
    drill = call(h, "POST", "/powerful/cus/CUS-1/drill", {"filters": {}, "by": "customer", "id": cid})
    st = requests.get(f"{API}/reports/v3/customer-statement", params={"customer": cid}, headers=h, timeout=60).json()
    assert row["billed"] == sum(x["bill"] for x in drill["rows"]) == st["totals"]["bill"] - KEPT


def test_live_plus_cancelled_cus1_equals_the_statement(admin_headers, kept):
    h, cid = admin_headers, kept["customer"]
    row = _row(h, cid, [*LIVE_BOOKING_STATUSES, "Cancelled"])
    st = requests.get(f"{API}/reports/v3/customer-statement", params={"customer": cid}, headers=h, timeout=60).json()
    assert {b["booking_id"] for b in row["bookings"]} == {kept["active"], kept["cancelled"]}
    assert row["billed"] == st["totals"]["bill"]
