"""B1 tscheck section-access tester (preview; idempotent, through the API; --purge deactivates the user).
Role "tscheck-b1 Collections" = Payments → Received (See + Can change) + Reports → Powerful → FIN-2 (See), built from
the section tree (JRN-490). User tscheck.b1@kkt.in / DEMO_PASSWORD."""

import os
import sys

import requests

BASE = os.environ.get("SEED_BASE", "http://localhost:8001") + "/api"
PW = os.environ["DEMO_PASSWORD"]
ROLE, EMAIL = "tscheck-b1 Collections", "tscheck.b1@kkt.in"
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
tree = requests.get(f"{BASE}/access/sections", headers=h).json()["tree"]


def leaf(nodes, id_):
    for n in nodes:
        if n["id"] == id_:
            return n
        if "children" in n and (hit := leaf(n["children"], id_)):
            return hit


rec, fin2 = leaf(tree, "payments.received"), leaf(tree, "reports.powerful.FIN-2")
perms = sorted({*rec["see"], *rec["change"], *fin2["see"]})
roles = requests.get(f"{BASE}/roles?page_size=100", headers=h).json()["items"]
role = next((r for r in roles if r["name"] == ROLE), None)
if not role:
    r = requests.post(f"{BASE}/roles", json={"name": ROLE, "description": "B1: Payments Received + FIN-2 (JRN-490)",
                                            "permissions": perms}, headers=h)  # fmt: skip
    assert r.status_code == 201, r.text
    role = r.json()
if not users:
    r = requests.post(f"{BASE}/users", json={"name": "tscheck Bina (Collections)", "email": EMAIL, "password": PW,
                                            "role_id": role["id"]}, headers=h)  # fmt: skip
    assert r.status_code in (200, 201), r.text
print("role", role["id"], "perms", role["permissions"], "user", EMAIL)
