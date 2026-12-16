"""App-track preview fixtures in KKT (root 2026-12-16), only through the website's own APIs and idempotent.
1. cancels the two AP-BK wizard test bookings (no payments, so no refund row) and checks their flats are Available;
2. one staff person "ZZ App Sales NoP5": the wizard's Sales rights, no P5 right, all projects, email login + phone PIN.
No phone link (the Expo agent links, the Owner approves).  usage: python tools/app_track_fixture.py"""

import json
import sys
import uuid

import httpx

B = (sys.argv[sys.argv.index("--base") + 1] if "--base" in sys.argv else "http://localhost:8001") + "/api"
CANCEL = ("BK-2627-3375", "BK-2627-3376")
ROLE = "ZZ App Sales NoP5"
EMAIL, PASSWORD, PHONE, PIN, PIN_TEMP = "zz.app.sales.nop5@kkt.in", "Kkt@12345", "9876500915", "731864", "640271"
PERMS = [
    "sales.customer.view",
    "sales.customer.create",
    "sales.customer.edit",
    "sales.booking.view",
    "sales.booking.create",
    "masters.project.view",
    "masters.flat.view",
    "ownerapp.phone.link",
]  # fmt: skip  (link: root 2026-12-16)
P5 = "reports.cash_vs_account.view"


def items(j):
    return j if isinstance(j, list) else (j.get("items") or [])


def ok(r):
    assert r.status_code in (200, 201), f"{r.request.method} {r.request.url.path} {r.status_code} {r.text[:400]}"
    return r.json()


def main():
    t = ok(httpx.post(f"{B}/auth/login", json={"email": "admin@kkt.in", "password": "Kkt@12345"}, timeout=60))[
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
    role = next((r for r in items(ok(c.get("/roles"))) if r.get("name") == ROLE), None)
    if role and set(PERMS) - set(
        role.get("permissions") or []
    ):  # a right added later: PATCH the role the website's way
        body = {"permissions": sorted(set(role["permissions"]) | set(PERMS)), "version": role.get("version")}
        role = ok(c.patch(f"/roles/{role['id']}", json=body))

    role = role or ok(
        c.post(
            "/roles", json={"name": ROLE, "description": "App track: wizard Sales rights, no P5", "permissions": PERMS}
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
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
