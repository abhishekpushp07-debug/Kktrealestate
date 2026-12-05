"""Phase 3E REQ-257: discounts + waivers on the demo through the real API (idempotent; never touches project Ye or QA rows).
Two discounted bookings (one at booking, one on revision) and every waiver state: approved Account share, approved
charge line, owner self-approved then cancelled, pending, rejected."""

import os
import sys
import uuid

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools._env import DEMO_PASSWORD  # noqa: E402

BASE = os.environ.get("STORY_BASE_URL", "http://localhost:8001") + "/api"
BYPASS = {"X-Rate-Limit-Bypass": os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", "kkt-test-bypass-local")}
TAG = "Demo:"


class S:
    def __init__(self, email):
        r = requests.post(
            f"{BASE}/auth/login", json={"email": email, "password": DEMO_PASSWORD}, headers=BYPASS, timeout=30
        )
        r.raise_for_status()
        self.h = {**BYPASS, "Authorization": f"Bearer {r.json()['access_token']}"}

    def call(self, m, path, body=None, **params):
        r = requests.request(
            m,
            BASE + path,
            json=body,
            params=params or None,
            timeout=120,
            headers={**self.h, "Idempotency-Key": str(uuid.uuid4())},
        )
        if r.status_code >= 300:
            raise RuntimeError(f"{m} {path} → {r.status_code} {r.text[:300]}")
        return r.json()

    def get(self, path, **p):
        return self.call("GET", path, **p)

    def post(self, path, body=None):
        return self.call("POST", path, body or {})


def book(adm, flat, name, phone, discount=0, reason=None):
    """3J v2: cost the flat in Masters → Flat cost & parking, then book on the price card (P5 mode 20 %)."""
    found = adm.get("/customers", search=phone[-10:], page_size=5)["items"]
    cust = found[0] if found else adm.post("/customers", {"full_name": name, "phone": phone})
    cost = adm.call(
        "PUT",
        f"/flat-cost/{flat['id']}",
        {"flat": {"mode": "fixed", "amount": int(flat["price"])}, "maintenance": {"mode": "fixed", "amount": 200000}},
    )
    t = cost["totals"]
    total = t["total"] - discount
    body = {
        "flat_id": flat["id"],
        "customer_id": cust["id"],
        "booking_date": adm.today,
        "price": {
            "discount_mode": "total",
            "discount_total": discount,
            "p5": round(total * 0.2),
            "locked": {
                "flat_value": t["flat"],
                "parking": t["parking"],
                "maintenance": t["maintenance"],
                "others_total": t["others_total"],
            },
        },
        "remarks": "demo 3E",
        **({"discount_reason": reason} if reason else {}),
    }
    return adm.post("/bookings", body)


def main():
    adm, acc = S("admin@kkt.in"), S("accounts@kkt.in")
    from tools.connection_matrix import _today

    adm.today = _today(adm)
    if any(w["reason"].startswith(TAG) for w in adm.get("/waivers")["items"]):
        older_booking_waiver(adm, acc)
        print("demo_3e: already seeded")
        return
    sgh = next(p for p in adm.get("/projects")["items"] if p.get("code") == "SGH")
    flats = [
        f for f in adm.get("/flats", project_id=sgh["id"], status="Available", page_size=50)["items"] if f.get("price")
    ]
    f1, f2 = flats[0], flats[1]
    b1 = book(adm, f1, "Rohit Agarwal", "+919835011221", 150000, f"{TAG[:-1]} festival offer")
    b2 = book(adm, f2, "Meera Joshi", "+919835011222")
    cur = adm.get(f"/bookings/{b2['id']}")
    total = cur["agreement_value_paise"] // 100  # 3J v2: a revision moves the P5 mode / Account split
    adm.post(
        f"/bookings/{b2['id']}/agreement-revisions",
        {
            "cash_agreed": round(total * 0.3),
            "account_agreed": total - round(total * 0.3),
            "reason": "Demo corner-unit adjustment",
            "version": cur.get("version"),
        },
    )

    def req(s, bid, target, amt, reason):
        return s.post("/waivers", {"booking_id": bid, "target": target, "amount": amt, "reason": f"{TAG} {reason}"})

    acct, cash = {"kind": "share", "share": "Account"}, {"kind": "share", "share": "Cash"}
    out = []
    w = req(acc, b1["id"], acct, 25000, "possession delay goodwill")
    out.append(adm.post(f"/waivers/{w['id']}/approve"))
    out.append(req(acc, b1["id"], cash, 10000, "rounding off P5 mode share"))  # stays Pending
    w = req(acc, b2["id"], acct, 5000, "late-fee relief asked")
    out.append(adm.post(f"/waivers/{w['id']}/reject", {"reason": "Payment was not late — no relief due"}))
    oc_b = next(
        b
        for b in adm.get("/bookings", status="Active", page_size=200)["items"]
        if b.get("project_id") == sgh["id"]
        and (b.get("summary") or {}).get("other_charges_due_paise", 0) >= 1000000
        and not (b.get("customer_name") or "").startswith("QA ")
    )
    d = adm.get(f"/bookings/{oc_b['id']}")
    line = next(x for x in d["other_charges"] if (x.get("demanded_paise") or 0) > (x.get("paid_paise") or 0))
    w = req(acc, oc_b["id"], {"kind": "line", "line_id": line["line_id"]}, 5000, f"{line['name']} part waived")
    out.append(adm.post(f"/waivers/{w['id']}/approve"))
    w = req(adm, oc_b["id"], {"kind": "line", "line_id": line["line_id"]}, 2000, "owner goodwill (cancelled later)")
    out.append(adm.post(f"/waivers/{w['id']}/cancel", {"reason": "Raised on the wrong charge"}))
    for x in out:
        print(x["waiver_number"], x["status"], x.get("cn_number") or "", x["booking_number"], x["amount_paise"] / 100)
    older_booking_waiver(adm, acc)


def older_booking_waiver(adm, acc):
    """3H note: a booking made before this month gets a waiver approved today — after the prior month end — so an
    As-of of that month end must ignore it (the "later waiver" case on a booking that already existed then)."""
    reason = f"{TAG} older booking, approved after month end"
    if any(w["reason"] == reason for w in adm.get("/waivers", page_size=200)["items"]):
        return
    month_start = adm.today[:8] + "01"
    old = next(
        b
        for b in adm.get("/bookings", status="Active", page_size=200)["items"]
        if (b.get("booking_date") or "9999") < month_start
        and (b.get("summary") or {}).get("account_due_paise", 0) >= 2000000
        and not (b.get("customer_name") or "").startswith("QA ")
    )
    w = acc.post(
        "/waivers",
        {"booking_id": old["id"], "target": {"kind": "share", "share": "Account"}, "amount": 15000, "reason": reason},
    )
    x = adm.post(f"/waivers/{w['id']}/approve")
    print(
        x["waiver_number"], x["status"], x["booking_number"], "booked", old.get("booking_date"), x["amount_paise"] / 100
    )


if __name__ == "__main__":
    main()
