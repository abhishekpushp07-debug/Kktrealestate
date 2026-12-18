"""R12a-r1 tester fixture, seeded only through the website's own APIs and idempotent (re-run finds what exists).
TS7202: a one-project staff user (Q02H1 only) with cheque-clear + refund-pay, plus a cheque in hand and a refund due
on Q02H2. TS7101: 2 Available flats. Never touches KKT.  usage: python tools/r12_e2e_fixture.py [--base URL]"""

import datetime as dt
import json
import sys
import uuid

import httpx

B = (sys.argv[sys.argv.index("--base") + 1] if "--base" in sys.argv else "http://localhost:8001") + "/api"
TODAY = dt.date.today().isoformat()
ROLE = "R12 e2e scope guard"
EMAIL, PASSWORD = "r12e2e.scope@tscheck.in", "R12e2e@Scope1"
PERMS = [
    "finance.cheque.clear",
    "finance.refund.pay",
    "finance.payment.view",
    "finance.refund.view",
    "sales.booking.view",
]


def items(j):
    return j if isinstance(j, list) else (j.get("items") or [])


def client(code, phone):
    r = httpx.post(f"{B}/auth/staff/login", json={"code": code, "phone": phone, "pin": "582913"}, timeout=60)
    r.raise_for_status()
    return httpx.Client(base_url=B, headers={"Authorization": "Bearer " + r.json()["access_token"]}, timeout=120)


def ok(r):
    assert r.status_code in (200, 201), f"{r.request.method} {r.request.url.path} {r.status_code} {r.text[:400]}"
    return r.json()


def idem():
    return {"Idempotency-Key": str(uuid.uuid4())}


def project(c, code):
    return next(p for p in items(c.get("/projects").json()) if p.get("code") == code)


def available(c, pid):
    return items(ok(c.get("/flats", params={"project_id": pid, "status": "Available", "limit": 100})))


def ensure_available(c, pid, n):
    if len(available(c, pid)) < n:
        blk = items(ok(c.get("/blocks", params={"project_id": pid})))[0]
        ft = next(f.get("flat_type_id") for f in items(ok(c.get("/flats", params={"block_id": blk["id"], "limit": 5}))))
        ok(
            c.post(
                f"/blocks/{blk['id']}/floors",
                json={"count": 1, "flats_per_floor": max(n, 2), "flat_type_id": ft, "apply_type_defaults": True},
            )
        )
    flats = items(ok(c.get("/flats", params={"project_id": pid, "limit": 100})))
    src = ok(c.get(f"/flat-cost/{next(f['id'] for f in flats if f['status'] == 'Booked')}"))["cost"]
    for f in available(c, pid):
        if not ok(c.get(f"/flat-cost/{f['id']}")).get(
            "ready"
        ):  # same Flat cost as the project's priced flats, through Masters -> Flat cost
            ok(
                c.put(
                    f"/flat-cost/{f['id']}",
                    json={k: src.get(k) for k in ("flat", "parking", "maintenance")} | {"others": []},
                )
            )
    return available(c, pid)


def own_booking(c, name):
    for b in items(ok(c.get("/bookings", params={"limit": 100, "search": name}))):
        if b.get("customer_name") == name:
            return b


def book(c, pid, name):
    b = own_booking(c, name)
    if b:
        return b
    f = ensure_available(c, pid, 1)[0]
    cu = ok(c.post("/customers", json={"full_name": name, "phone": "9" + uuid.uuid4().int.__str__()[:9]}))
    return ok(
        c.post(
            "/bookings", json={"flat_id": f["id"], "customer_id": cu["id"], "booking_date": TODAY, "price": {"p5": 0}}
        )
    )


def pay(c, bk, mode, ref):
    modes = {m["code"]: m["id"] for m in items(ok(c.get("/master/payment-modes")))}
    bank = items(ok(c.get("/master/bank-accounts")))[0]["id"]
    body = {
        "booking_id": bk["id"],
        "amount": 10000,
        "payment_date": TODAY,
        "payment_mode_id": modes[mode],
        "payment_category": "Account",
        "bank_account_id": bank,
        "instrument": {"number": ref, "bank_name": "SBI", "date": TODAY},
        "allocation": "auto",
    }
    return ok(c.post("/payments", json=body, headers=idem()))


def ts7202(out):
    c = client("TS7202", "9876572002")
    h1, h2 = project(c, "Q02H1"), project(c, "Q02H2")
    role = next((r for r in items(ok(c.get("/roles"))) if r.get("name") == ROLE), None)
    role = role or ok(
        c.post(
            "/roles",
            json={"name": ROLE, "description": "R12 e2e: one-project user for the scope guard", "permissions": PERMS},
        )
    )
    u = next((x for x in items(ok(c.get("/users", params={"limit": 100}))) if x.get("email") == EMAIL), None)
    u = u or ok(
        c.post(
            "/users",
            json={
                "name": "R12 e2e Q02H1-only",
                "email": EMAIL,
                "password": PASSWORD,
                "role_ids": [role["id"]],
                "project_scope": [h1["id"]],
            },
        )
    )
    # cheque in hand on Q02H2
    bk = book(c, h2["id"], "tscheck-r12e2e-cheque")
    pays = items(ok(c.get("/payments", params={"booking_id": bk["id"], "limit": 50})))
    chq = next((p for p in pays if p.get("status") == "Pending"), None)
    chq = chq or pay(c, bk, "CHEQUE", "R12E2E" + uuid.uuid4().hex[:6].upper())
    # refund due on Q02H2: booking paid by NEFT, then cancelled with a refund
    rb = book(c, h2["id"], "tscheck-r12e2e-refund")
    if rb.get("status") != "Cancelled":
        if not items(ok(c.get("/payments", params={"booking_id": rb["id"], "limit": 50}))):
            pay(c, rb, "NEFT_RTGS", "R12E2EN" + uuid.uuid4().hex[:6].upper())
        rb = ok(c.get(f"/bookings/{rb['id']}"))
        ok(
            c.post(
                f"/bookings/{rb['id']}/cancel",
                json={
                    "reason": "R12 e2e refund fixture",
                    "deduction": 0,
                    "refund": 10000,
                    "version": rb.get("version"),
                },
                headers=idem(),
            )
        )
    ref = next(
        r
        for r in items(ok(c.get("/refunds", params={"project_id": h2["id"], "limit": 100})))
        if r.get("booking_id") == rb["id"]
    )
    chq = ok(c.get(f"/payments/{chq['id']}"))
    out["TS7202"] = {
        "projects": {"Q02H1": h1["id"], "Q02H2": h2["id"]},
        "role": {"id": role["id"], "name": ROLE, "permissions": PERMS},
        "user": {"id": u["id"], "email": EMAIL, "password": PASSWORD, "project_scope": ["Q02H1"]},
        "cheque_in_hand": {
            "payment_id": chq["id"],
            "receipt_number": chq.get("receipt_number"),
            "status": chq.get("status"),
            "booking": bk.get("booking_number"),
            "project": "Q02H2",
        },
        "refund_due": {
            "refund_id": ref["id"],
            "refund_number": ref.get("refund_number"),
            "status": ref.get("status"),
            "booking": rb.get("booking_number"),
            "project": "Q02H2",
        },
    }


def ts7101(out):
    c = client("TS7101", "9876571001")
    projs = items(c.get("/projects").json())
    have = [(p, f) for p in projs for f in available(c, p["id"])]
    if len(have) < 2:
        have = [(projs[0], f) for f in ensure_available(c, projs[0]["id"], 2)]
    out["TS7101"] = {
        "available_flats": [
            {
                "flat_id": f["id"],
                "flat_number": f.get("flat_number"),
                "project": p.get("code"),
                "price": f.get("price") or f.get("total_price"),
            }
            for p, f in have
        ]
    }


if __name__ == "__main__":
    out = {}
    ts7202(out)
    ts7101(out)
    print(json.dumps(out, indent=1))
