"""B1b tscheck one-report tester (preview; idempotent, through the API; --purge deactivates the user).
Role "tscheck-b1b One report" = FIN-2 only (own code) + classic Customer status only (own See, no export) — no shared
code, so every sibling report stays closed (JRN-496). User tscheck.b1b@kkt.in / DEMO_PASSWORD."""

import os
import sys

import requests

BASE = os.environ.get("SEED_BASE", "http://localhost:8001") + "/api"
PW = os.environ["DEMO_PASSWORD"]
ROLE, EMAIL = "tscheck-b1b One report", "tscheck.b1b@kkt.in"
PERMS = ["reports.fin2.view", "reports.r_customer_status.view"]
h = {
    "Authorization": "Bearer "
    + requests.post(f"{BASE}/auth/login", json={"email": "admin@kkt.in", "password": PW}).json()["access_token"]
}
users = [u for u in requests.get(f"{BASE}/users?search={EMAIL}", headers=h).json()["items"] if u["email"] == EMAIL]
if "--purge" in sys.argv:
    for u in users:
        r = requests.patch(f"{BASE}/users/{u['id']}", json={"is_active": False, "version": u.get("version")}, headers=h)
        print("deactivated", EMAIL, r.status_code)
    sys.exit(0)
roles = requests.get(f"{BASE}/roles?page_size=200", headers=h).json()["items"]
role = next((r for r in roles if r["name"] == ROLE), None)
if not role:
    r = requests.post(f"{BASE}/roles", json={"name": ROLE, "description": "B1b: FIN-2 + Customer status, own codes only",
                                            "permissions": PERMS}, headers=h)  # fmt: skip
    assert r.status_code == 201, r.text
    role = r.json()
if not users:
    r = requests.post(f"{BASE}/users", json={"name": "tscheck Ravi (One report)", "email": EMAIL, "password": PW,
                                            "role_id": role["id"]}, headers=h)  # fmt: skip
    assert r.status_code in (200, 201), r.text
print("role", role["id"], "perms", role["permissions"], "user", EMAIL)
