"""A5 tscheck no-visits Inquiries tester (preview; idempotent, through the API; --purge deactivates the user).
Role "tscheck-a5 No visits" = Accounts (Account only) + reports.lead_funnel.view, WITHOUT
reports.site_visit_conversion.view, so ENQ-4 is hidden for that user (JRN-478). User tscheck.novisit@kkt.in / DEMO_PASSWORD."""

import os
import sys

import requests

BASE = os.environ.get("SEED_BASE", "http://localhost:8001") + "/api"
PW = os.environ["DEMO_PASSWORD"]
ROLE, EMAIL, NO = "tscheck-a5 No visits", "tscheck.novisit@kkt.in", "reports.site_visit_conversion.view"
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
    src = next(r for r in roles if r["name"] == "Accounts (Account only)")
    acc = requests.get(f"{BASE}/roles/{src['id']}", headers=h).json()
    perms = sorted({p for p in acc["permissions"] if p != NO} | {"reports.lead_funnel.view"})
    r = requests.post(f"{BASE}/roles", json={"name": ROLE, "description": "A5: leads without site-visit reports (JRN-478)",
                                            "permissions": perms}, headers=h)  # fmt: skip
    assert r.status_code == 201, r.text
    role = r.json()
if not users:
    r = requests.post(f"{BASE}/users", json={"name": "tscheck Vikram (No visits)", "email": EMAIL, "password": PW,
                                            "role_id": role["id"]}, headers=h)  # fmt: skip
    assert r.status_code in (200, 201), r.text
print("role", role["id"], "user", EMAIL, "visits" if NO in role.get("permissions", []) else "no visit reports")
