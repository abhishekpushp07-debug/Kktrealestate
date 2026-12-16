"""App-track preview fixtures in KKT (root 2026-12-16), only through the website's own APIs and idempotent.
1. cancels the two AP-BK wizard test bookings (no payments, so no refund row) and checks their flats are Available;
2. one staff person "ZZ App Sales NoP5": the wizard's Sales rights, no P5 right, all projects, email login + phone PIN.
No phone link (the Expo agent links, the Owner approves).  usage: python tools/app_track_fixture.py"""

import json
import os
import sys
import uuid
from datetime import date
from pathlib import Path

import httpx
from dotenv import load_dotenv

B = (sys.argv[sys.argv.index("--base") + 1] if "--base" in sys.argv else "http://localhost:8001") + "/api"
CANCEL = ("BK-2627-3375", "BK-2627-3376")
ROLE = "ZZ App Sales NoP5"
load_dotenv(Path(__file__).resolve().parents[1] / ".env")
PASSWORD = os.environ["DEMO_PASSWORD"]  # the demo password is configuration (CR-3), never a literal
EMAIL, PHONE, PIN, PIN_TEMP = "zz.app.sales.nop5@kkt.in", "9876500915", "731864", "640271"
LINK = "ownerapp.phone.link"
P5 = "reports.cash_vs_account.view"


def items(j):
    return j if isinstance(j, list) else (j.get("items") or [])


def ok(r):
    assert r.status_code in (200, 201), f"{r.request.method} {r.request.url.path} {r.status_code} {r.text[:400]}"
    return r.json()


def main():
    t = ok(httpx.post(f"{B}/auth/login", json={"email": "admin@kkt.in", "password": PASSWORD}, timeout=60))[
        "access_token"
    ]
    c = httpx.Client(base_url=B, headers={"Authorization": "Bearer " + t}, timeout=120)
    out = {"cancelled": []}
    for n in CANCEL:
        b = next(
            x for x in items(ok(c.get("/bookings", params={"search": n, "limit": 10}))) if x.get("booking_number") == n
        )
        b = ok(c.get(f"/bookings/{b['id']}"))
        if b["status"] == "Active":
            assert not items(ok(c.get("/payments", params={"booking_id": b["id"], "limit": 50}))), f"{n} has payments"
            body = {"reason": "App wizard test (AP-BK)", "deduction": 0, "refund": 0, "version": b.get("version")}
            ok(c.post(f"/bookings/{b['id']}/cancel", json=body, headers={"Idempotency-Key": str(uuid.uuid4())}))
            b = ok(c.get(f"/bookings/{b['id']}"))
        f = ok(c.get(f"/flats/{b['flat_id']}"))
        refunds = [r for r in items(ok(c.get("/refunds", params={"limit": 100}))) if r.get("booking_id") == b["id"]]
        out["cancelled"].append({"booking": n, "id": b["id"], "status": b["status"], "flat": f.get("flat_number"),
                                 "flat_status": f.get("status"), "refund_rows": len(refunds)})  # fmt: skip
    roles = items(ok(c.get("/roles")))
    sales = next(r for r in roles if r.get("name") == "Sales")  # KKT's real Sales role (one role of that name)
    want = sorted(
        (set(sales.get("permissions") or []) - {P5}) | {LINK}
    )  # root 2026-12-16: a copy of Sales, no P5, + link
    role = next((r for r in roles if r.get("name") == ROLE), None)
    if role and sorted(role.get("permissions") or []) != want:
        role = ok(c.patch(f"/roles/{role['id']}", json={"permissions": want, "version": role.get("version")}))
    role = role or ok(
        c.post(
            "/roles",
            json={"name": ROLE, "description": "App track: KKT Sales rights, no P5, + phone link", "permissions": want},
        )
    )
    u = next(
        (x for x in items(ok(c.get("/users", params={"limit": 100, "search": EMAIL}))) if x.get("email") == EMAIL), None
    )
    if not u:
        u = ok(c.post("/users", json={"name": ROLE, "email": EMAIL, "password": PASSWORD, "phone": PHONE, "role_ids": [role["id"]],
                                      "project_scope": ["*"]}))  # fmt: skip
    staff = {"code": "KK0001", "phone": PHONE}
    r = httpx.post(f"{B}/auth/staff/login", json=staff | {"pin": PIN}, timeout=60)
    if (
        r.status_code != 200 or "access_token" not in r.json()
    ):  # the admin sets a temporary PIN, the person sets their own
        tmp = httpx.post(f"{B}/auth/staff/login", json=staff | {"pin": PIN_TEMP}, timeout=60)
        if tmp.status_code != 200:
            ok(c.post(f"/staff/users/{u['id']}/pin", json={"pin": PIN_TEMP}))
            tmp = httpx.post(f"{B}/auth/staff/login", json=staff | {"pin": PIN_TEMP}, timeout=60)
        ok(
            httpx.post(
                f"{B}/auth/staff/first-pin",
                json={"pin_token": ok(tmp)["pin_token"], "new_pin": PIN, "confirm_pin": PIN},
                timeout=60,
            )
        )
    me = ok(httpx.post(f"{B}/auth/staff/login", json=staff | {"pin": PIN}, timeout=60))
    perms = (
        ok(httpx.get(f"{B}/auth/me", headers={"Authorization": "Bearer " + me["access_token"]}, timeout=60)).get(
            "permissions"
        )
        or []
    )
    out["user"] = {"id": u["id"], "email": EMAIL, "phone": PHONE, "role": role["id"], "pin_login": True, "p5": P5 in perms,
                   "perms": sorted(perms)}  # fmt: skip
    out["payment_booking"] = pay_booking(c)
    if "--cancel-payment-booking" in sys.argv:  # root 2026-12-16, after the AP-PY pocket
        out["payment_booking_cancel"] = cancel_pay_booking(c, out["payment_booking"]["id"])
    print(json.dumps(out, indent=1))


def cancel_pay_booking(c, bid) -> dict:
    """The website's own cancel with refund = the cleared money; the refund row it makes is settled through the website's
    own Refunds -> Pay (a book entry: no money moves through the ERP; the test receipts were book entries too)."""
    b = ok(c.get(f"/bookings/{bid}"))
    pays = items(ok(c.get("/payments", params={"booking_id": bid, "limit": 50})))
    cleared = sum(p["amount_paise"] for p in pays if p.get("status") == "Cleared")
    if b["status"] == "Active":
        body = {
            "reason": "App payment test (AP-PY)",
            "deduction": 0,
            "refund": cleared / 100,
            "version": b.get("version"),
        }
        ok(c.post(f"/bookings/{bid}/cancel", json=body, headers={"Idempotency-Key": str(uuid.uuid4())}))
    rfs = [r for r in items(ok(c.get("/refunds", params={"limit": 100}))) if r.get("booking_id") == bid]
    bank = items(ok(c.get("/master/bank-accounts")))[0]["id"]
    for r in rfs:
        if r.get("status") == "Pending":
            pay = {
                "paid_date": date.today().isoformat(),
                "mode": "NEFT_RTGS",
                "bank_account_id": bank,
                "reference": "AP-PY test reversal",
            }
            ok(c.post(f"/refunds/{r['id']}/pay", json=pay, headers={"Idempotency-Key": str(uuid.uuid4())}))
    b = ok(c.get(f"/bookings/{bid}"))
    rfs = [r for r in items(ok(c.get("/refunds", params={"limit": 100}))) if r.get("booking_id") == bid]
    f = ok(c.get(f"/flats/{b['flat_id']}"))
    paid = [(p.get("receipt_number"), p.get("status"), p["amount_paise"]) for p in pays]
    rows = [(r.get("refund_number"), r.get("status"), r.get("amount_total_paise")) for r in rfs]
    return {"status": b["status"], "cleared_paise": cleared, "payments": paid, "refunds": rows, "flat": f.get("flat_number"),
            "flat_status": f.get("status")}  # fmt: skip


def pay_booking(c) -> dict:
    """root 2026-12-16: ONE Active booking for the app's payment pocket: "ZZ App Test 3" (9000000003), an Available
    priced flat, the tower's standard plan (the website's default), no P5 split; the website's own create route."""
    name = "ZZ App Test 3"
    b = next(
        (
            x
            for x in items(ok(c.get("/bookings", params={"search": name, "limit": 50})))
            if x.get("customer_name") == name
        ),
        None,
    )
    if not b:
        cu = next(
            (
                x
                for x in items(ok(c.get("/customers", params={"search": "9000000003", "limit": 20})))
                if x.get("phone") == "9000000003"
            ),
            None,
        )
        cu = cu or ok(c.post("/customers", json={"full_name": name, "phone": "9000000003"}))
        flats = items(ok(c.get("/flats", params={"status": "Available", "limit": 100})))
        f = next(f for f in flats if ok(c.get(f"/flat-cost/{f['id']}")).get("ready"))
        body = {
            "flat_id": f["id"],
            "customer_id": cu["id"],
            "booking_date": date.today().isoformat(),
            "price": {"p5": 0},
        }
        b = ok(c.post("/bookings", json=body, headers={"Idempotency-Key": str(uuid.uuid4())}))
    b = ok(c.get(f"/bookings/{b['id']}"))
    f = ok(c.get(f"/flats/{b['flat_id']}"))
    return {"booking": b.get("booking_number"), "id": b["id"], "flat": f.get("flat_number"), "block": b.get("block_name"),
            "status": b["status"], "plan": (b.get("payment_plan_snapshot") or {}).get("name"), "cash_agreed_paise": b.get("cash_agreed_paise")}  # fmt: skip


if __name__ == "__main__":
    main()
