"""B2 tscheck history testers (preview; idempotent, through the API; --purge deactivates the users).
- tscheck.b2view@kkt.in  role "tscheck-b2 History viewer" = admin.history.view + admin.history.export, no P5 power.
- tscheck.b2view2@kkt.in role "tscheck-b2 History view only" = admin.history.view (export refused).
- tscheck.b2owner@kkt.in Super Admin role (Owner-level: sees P5 rows and everything)."""

import os
import sys

import requests

BASE = os.environ.get("SEED_BASE", "http://localhost:8001") + "/api"
PW = os.environ["DEMO_PASSWORD"]
USERS = [
    ("tscheck.b2view@kkt.in", "tscheck Meera (History)", "9876500021", "tscheck-b2 History viewer",
     ["admin.history.view", "admin.history.export"]),
    ("tscheck.b2view2@kkt.in", "tscheck Arun (History view)", "9876500022", "tscheck-b2 History view only",
     ["admin.history.view"]),
    ("tscheck.b2owner@kkt.in", "tscheck Owner (B2)", "9876500023", "Super Admin", None),
]  # fmt: skip
h = {
    "Authorization": "Bearer "
    + requests.post(f"{BASE}/auth/login", json={"email": "admin@kkt.in", "password": PW}).json()["access_token"]
}
roles = {r["name"]: r for r in requests.get(f"{BASE}/roles?page_size=200", headers=h).json()["items"]}
for email, name, phone, role_name, perms in USERS:
    found = [u for u in requests.get(f"{BASE}/users?search={email}", headers=h).json()["items"] if u["email"] == email]
    if "--purge" in sys.argv:
        for u in found:
            r = requests.patch(
                f"{BASE}/users/{u['id']}", json={"is_active": False, "version": u.get("version")}, headers=h
            )
            print("deactivated", email, r.status_code)
        continue
    if role_name not in roles:
        r = requests.post(f"{BASE}/roles", json={"name": role_name, "description": "B2 history tester",
                                                "permissions": perms}, headers=h)  # fmt: skip
        assert r.status_code == 201, r.text
        roles[role_name] = r.json()
    if not found:
        r = requests.post(f"{BASE}/users", json={"name": name, "email": email, "password": PW, "phone": phone,
                                                "role_id": roles[role_name]["id"]}, headers=h)  # fmt: skip
        assert r.status_code in (200, 201), r.text
    print(email, "role", role_name, roles[role_name]["id"])
