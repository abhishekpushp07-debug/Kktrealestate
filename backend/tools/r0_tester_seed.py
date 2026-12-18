"""R0 tester seed (preview only): a Family member, a project loan with a due-soon repayment, and one example of each
Elite document — a tax invoice-cum-receipt, one with an advance part, a P5 receipt, and a reversed one."""

import json
import os
import sys
import uuid
from datetime import date, timedelta

import requests
from pymongo import MongoClient

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8001"
db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
s = requests.Session()
s.headers["X-Rate-Limit-Bypass"] = os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", "")
tok = s.post(f"{BASE}/api/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]}).json()
s.headers["Authorization"] = f"Bearer {tok['access_token']}"
out = {}
today = date.today()


def ok(r):
    assert r.status_code in (200, 201), (r.status_code, r.text[:300])
    return r.json()


# Family
fam_ids = {f["customer_id"] for f in db.family_members.find({"active": True}, {"customer_id": 1})}
cust = next(
    c for c in db.customers.find({}, {"_id": 0, "id": 1, "full_name": 1}).sort("full_name", 1) if c["id"] not in fam_ids
)
ok(s.post(f"{BASE}/api/family", json={"customer_id": cust["id"], "note": "Owner's cousin (tester seed)"}))
out["family_member"] = cust["full_name"]

# Project loan, first repayment due in 3 days, one general + one tower disbursement
blk = db.blocks.find_one({}, {"_id": 0, "id": 1, "name": 1})
loan = ok(s.post(f"{BASE}/api/project-loans", json={
    "bank": "State Bank of India", "branch": "Rajkot Main", "account_no": f"CF-{uuid.uuid4().hex[:6].upper()}",
    "sanction_amount": 5_00_00_000, "sanction_date": (today - timedelta(days=60)).isoformat(), "interest_pa": 10.5,
    "tenure_months": 36, "moratorium_months": 0, "repayment_type": "EMI",
    "first_due_date": (today + timedelta(days=3)).isoformat(), "notes": "Construction finance (tester seed)"}))  # fmt: skip
lid = loan["id"]
ok(
    s.post(
        f"{BASE}/api/project-loans/{lid}/disbursements",
        json={"date": (today - timedelta(days=45)).isoformat(), "amount": 1_50_00_000, "reference": "DISB-1"},
    )
)  # noqa: E501
ok(
    s.post(
        f"{BASE}/api/project-loans/{lid}/disbursements",
        json={
            "date": (today - timedelta(days=15)).isoformat(),
            "amount": 75_00_000,
            "block_id": blk["id"],
            "reference": "DISB-2",
        },
    )
)  # noqa: E501
d = ok(s.get(f"{BASE}/api/project-loans/{lid}"))
first = sorted(d.get("repayments") or d.get("schedule") or [], key=lambda r: r["due_date"])[0]
out["loan"] = {"bank": "State Bank of India", "account_no": loan.get("account_no"), "sanction": "₹5,00,00,000",
               "disbursed": "₹2,25,00,000 (₹1.5 Cr General + ₹75 L " + blk["name"] + ")",
               "rows": len(d.get("repayments") or d.get("schedule") or []),
               "due_soon": {"due_date": first["due_date"], "amount_paise": first["amount_paise"]}}  # fmt: skip

# Receipts
modes = {m["code"]: m["id"] for m in db.payment_modes.find({}, {"_id": 0, "code": 1, "id": 1})}
acct = db.bank_accounts.find_one({"is_active": True}, {"_id": 0, "id": 1})["id"]
bks = [
    b["id"]
    for b in db.bookings.find({"status": "Active", "pricing.model": "3j-v2"}, {"id": 1}).sort("booking_number", 1)
]


def pay(bid, code, amount):
    body = {"booking_id": bid, "payment_mode_id": modes[code], "amount": amount, "payment_date": today.isoformat(),
            "allocation": "auto", "remarks": "R0 tester seed"}  # fmt: skip
    if code != "CASH":
        body |= {
            "bank_account_id": acct,
            "instrument": {"number": f"UPI{uuid.uuid4().hex[:8]}", "date": today.isoformat()},
        }  # noqa: E501
    r = s.post(f"{BASE}/api/payments", json=body, headers={"Idempotency-Key": str(uuid.uuid4())})
    return r.json() if r.status_code in (200, 201) else None


def fact(p):
    m = ok(s.get(f"{BASE}/api/payments/{p['id']}/document/meta"))
    b = db.bookings.find_one({"id": p["booking_id"]}, {"booking_number": 1})
    adv = sum(
        a["amount_paise"]
        for a in (db.payments.find_one({"id": p["id"]}).get("allocations") or [])
        if a.get("kind") == "ADVANCE"
    )  # noqa: E501
    return {"kind": m["kind"], "number": m["number"], "ref": p["receipt_number"], "booking": b["booking_number"],
            "amount_paise": p["amount_paise"], "advance_paise": adv}  # fmt: skip


want = {"invoice": None, "advance": None, "p5": None, "reversed": None}
for bid in bks:
    if not want["invoice"] and (p := pay(bid, "UPI", 25_000)):
        want["invoice"] = fact(p)
    elif not want["p5"] and (p := pay(bid, "CASH", 15_000)):
        want["p5"] = fact(p)
    elif not want["advance"] and (p := pay(bid, "UPI", 9_00_000)):
        f = fact(p)
        if f["advance_paise"]:
            want["advance"] = f
    elif not want["reversed"] and (p := pay(bid, "UPI", 11_000)):
        ok(s.post(f"{BASE}/api/payments/{p['id']}/reverse", json={"reason": "Cheque entered twice (tester seed)"}))
        want["reversed"] = fact(p) | {"reversed_reason": "Cheque entered twice (tester seed)"}
    if all(want.values()):
        break
out["receipts"] = want
print(json.dumps(out, ensure_ascii=False, indent=1))
