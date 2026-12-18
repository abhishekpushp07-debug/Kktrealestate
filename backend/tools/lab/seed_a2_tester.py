"""Phase A2: Customers seed facts for the independent tester (preview, idempotent, tagged tscheck, purgeable).
Adds what CUS-1…5 need and prints the facts (paise and ₹ side by side):
  - one customer with complete KYC & documents (Masters documents uploaded through /api/documents, KYC Verified);
  - one promise-to-pay note on a Call-now booking (there is no API for it: the note is set on the booking, tscheck);
and reports what already exists: Family customers, a cancellation with refund pending and one paid, a flat transfer,
an approved waiver, customers with missing items.
  python tools/lab/seed_a2_tester.py           seed + facts
  python tools/lab/seed_a2_tester.py --purge   remove exactly what this seed added"""

import io
import os
import sys

import requests
from pymongo import MongoClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _env import DEMO_PASSWORD

with open("/app/frontend/.env") as fh:
    BASE = fh.read().split("REACT_APP_BACKEND_URL=")[1].split()[0].rstrip("/") + "/api"
TAG = "tscheck-a2"
NOTE = "tscheck-a2: promised to pay after the Diwali bonus"
PNG = (b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89"
       b"\x00\x00\x00\rIDATx\x9cc\xf8\xff\xff?\x00\x05\xfe\x02\xfe\xa7V\xbd\xfa\x00\x00\x00\x00IEND\xaeB`\x82")  # fmt: skip


def inr(p: int) -> str:
    r = f"{abs(p) // 100}"
    head, tail = r[:-3], r[-3:]
    while len(head) > 2:
        tail, head = head[-2:] + "," + tail, head[:-2]
    return (
        ("−" if p < 0 else "")
        + "₹"
        + ((head + "," + tail) if head else tail)
        + (f".{abs(p) % 100:02d}" if p % 100 else "")
    )


def money(p) -> str:
    return f"{p} paise = {inr(p)}"


def _db():
    return MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]


def login(email):
    r = requests.post(f"{BASE}/auth/login", json={"email": email, "password": DEMO_PASSWORD}, timeout=30)
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def run(h, code, f=None):
    return requests.post(f"{BASE}/powerful/cus/{code}", json={"filters": f or {}}, headers=h, timeout=120).json()


def purge():
    db = _db()
    n = db.documents.delete_many({"file_name": {"$regex": f"^{TAG}"}}).deleted_count
    m = db.bookings.update_many({"promise_to_pay.tag": TAG}, {"$unset": {"promise_to_pay": ""}}).modified_count
    print(f"purged {n} tscheck documents, {m} promise note(s)")


def seed(h):
    db = _db()
    cus4 = run(h, "CUS-4")
    done = [x for x in cus4["rows"] if x["complete"]]
    if not done:  # a Verified customer with one booking that is not signed: every Masters document uploaded
        types = list(db.document_types.find({"is_active": True, "deleted_at": None,
                                             "applies_to": {"$in": ["customer", "booking"]}}, {"_id": 0}))  # fmt: skip
        pick = next(x for x in cus4["rows"] if x["checks"]["KYC verified"] == "✓"
                    and x["checks"].get("Agreement paper", "✓") == "✓" and x["customer_type"] == "Regular")  # fmt: skip
        for t in types:
            ent = pick["customer_id"] if t["applies_to"] == "customer" else pick["booking_id"]
            files = {"file": (f"{TAG}-{t['code']}.png", io.BytesIO(PNG), "image/png")}
            data = {"entity_type": t["applies_to"], "entity_id": ent, "document_type_id": t["id"]}
            r = requests.post(f"{BASE}/documents", files=files, data=data, headers=h, timeout=60)
            assert r.status_code == 201, r.text
    cus3 = run(h, "CUS-3")
    if not cus3["promises"]:
        b = cus3["cards"][0]
        db.bookings.update_one({"id": b["booking_id"]}, {"$set": {"promise_to_pay": {"note": NOTE, "tag": TAG}}})


def facts(h, ah):
    c1, c2, c3, c4, c5 = (run(h, f"CUS-{i}") for i in range(1, 6))
    t1 = c1["totals"]
    print(f"CUS-1: {t1['customers']} customers, {t1['bookings']} bookings, {t1['family']} Family customer(s);"
          f" Total due {money(t1['due'])}; Advance held {money(t1['advance'])} ({t1['advance_holders']} holders);"
          f" Net {money(t1['net'])}")  # fmt: skip
    for c in [x for x in c1["customers"] if x["customer_type"] == "Family"][:3]:
        print(f"  Family: {c['customer']} {c['code']} due {money(c['due'])}")
    t2 = c2["totals"]
    print(f"CUS-2: on time {t2['on_time']}/{t2['bills_due']} = {t2['on_time_pct']}%; A {t2['score_A']} B {t2['score_B']}"
          f" C {t2['score_C']} D {t2['score_D']} E {t2['score_E']} none {t2['score_none']}; bounced {t2['bounced']}")  # fmt: skip
    t3 = c3["totals"]
    print(f"CUS-3: Call now {t3['call_now']} = {money(t3['call_now_amount'])} (= FIN-3 Overdue); this week"
          f" {t3['this_week']}; watch {t3['watch']}; later {t3['later']}; promises {t3['promises']}")  # fmt: skip
    for p in c3["promises"]:
        print(f"  Promise: {p['customer']} {p['flat']} {p['booking']} — “{p['promise_note']}”")
    t4 = c4["totals"]
    print(f"CUS-4: {t4['complete']}/{t4['bookings']} complete; {t4['complete_pct']}% of items; missing KYC"
          f" {t4['missing_kyc']}; missing documents {t4['missing_docs']}; avg days pending {t4['avg_days_pending']}")  # fmt: skip
    for x in [r for r in c4["rows"] if r["complete"]][:2]:
        print(f"  Complete: {x['customer']} {x['flat']} {x['booking']}")
    for x in [r for r in c4["rows"] if not r["complete"]][:1]:
        print(f"  Missing: {x['customer']} {x['flat']} {x['booking']} — {', '.join(x['missing'])}")
    t5 = c5["totals"]
    print(f"CUS-5: cancellations {t5['cancellations']}; refunds owed {money(t5['refunds_owed'])}; refunds paid"
          f" {money(t5['refunds_paid'])}; forfeited {money(t5['forfeited'])}; transfers {t5['transfers']};"
          f" waivers {money(t5['waivers'])} ({t5['waivers_n']} approved)")  # fmt: skip
    for x in c5["cancellations"]:
        print(f"  Cancelled {x['booking']} {x['customer']} {x['date']}: received {money(x['received'])}, forfeited"
              f" {money(x['forfeited'])}, owed {money(x['refund_owed'])}, paid {money(x['refund_paid'])}")  # fmt: skip
    for x in c5["transfers"]:
        print(f"  Transfer {x['booking']} {x['customer']} {x['date']}: {x['move']} by {x['by']}")
    a5 = run(ah, "CUS-5")["totals"]
    print(f"CUS-5 Account-only: refunds owed {money(a5['refunds_owed'])}; paid {money(a5['refunds_paid'])}")


if __name__ == "__main__":
    if "--purge" in sys.argv:
        purge()
    else:
        h = login("admin@kkt.in")
        seed(h)
        facts(h, login("accounts.ao@kkt.in"))
