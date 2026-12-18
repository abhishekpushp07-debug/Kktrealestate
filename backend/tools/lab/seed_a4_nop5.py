"""A4-r1 tscheck no-P5 Projects tester (preview; idempotent, through the API; --purge deactivates the user).
Role "tscheck-a4 No-P5 Projects" = Accounts + reports.project_statement.view, WITHOUT reports.cash_vs_account.view,
so PRJ-1/PRJ-4 open in the Account-only view (REQ-863). User tscheck.nop5@kkt.in / DEMO_PASSWORD."""

import os
import sys

import requests

BASE = os.environ.get("SEED_BASE", "http://localhost:8001") + "/api"
PW = os.environ["DEMO_PASSWORD"]
ROLE, EMAIL, P5 = "tscheck-a4 No-P5 Projects", "tscheck.nop5@kkt.in", "reports.cash_vs_account.view"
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
roles = requests.get(f"{BASE}/roles?page_size=100", headers=h).json()["items"]
role = next((r for r in roles if r["name"] == ROLE), None)
if not role:
    acc = requests.get(f"{BASE}/roles/{next(r for r in roles if r['name'] == 'Accounts')['id']}", headers=h).json()
    perms = sorted({p for p in acc["permissions"] if p != P5} | {"reports.project_statement.view"})
    r = requests.post(f"{BASE}/roles", json={"name": ROLE, "description": "A4-r1: no P5, with Project statement (REQ-863 proof)",
                                            "permissions": perms}, headers=h)  # fmt: skip
    assert r.status_code == 201, r.text
    role = r.json()
if not users:
    r = requests.post(f"{BASE}/users", json={"name": "tscheck Nisha (No-P5 Projects)", "email": EMAIL, "password": PW,
                                            "role_id": role["id"]}, headers=h)  # fmt: skip
    assert r.status_code in (200, 201), r.text
print("role", role["id"], "user", EMAIL, "P5" if P5 in role.get("permissions", []) else "no P5")
