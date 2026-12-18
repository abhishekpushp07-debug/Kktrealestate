"""B3 tscheck staff fixtures (preview; idempotent, through the API; --purge deactivates them and withdraws tscheck requests).
- Company code: sets the TEST code KK0001 on the preview company only when no code is set (the Owner sets the real one).
- tscheck.b3sa@kkt.in / tscheck.b3sa2@kkt.in  Super Admins (not the Owner), phones 9876500031 / 9876500032.
- tscheck.b3email@kkt.in  email user (role "tscheck-b3 FIN-2 only") with phone 9876500033, for Set PIN on an email user.
- Role "tscheck-b3 FIN-2 only" = reports.fin2.view (FIN-2 opens, FIN-1 refused) for approving staff requests."""

import os
import sys

import requests
from pymongo import MongoClient

BASE = os.environ.get("SEED_BASE", "http://localhost:8001") + "/api"
PW = os.environ["DEMO_PASSWORD"]
ROLE = ("tscheck-b3 FIN-2 only", ["reports.fin2.view"])
USERS = [
    ("tscheck.b3sa@kkt.in", "tscheck Sana (Super Admin B3)", "9876500031", "Super Admin"),
    ("tscheck.b3sa2@kkt.in", "tscheck Kabir (Super Admin B3)", "9876500032", "Super Admin"),
    ("tscheck.b3email@kkt.in", "tscheck Ritu (email + PIN)", "9876500033", ROLE[0]),
]  # fmt: skip
h = {
    "Authorization": "Bearer "
    + requests.post(f"{BASE}/auth/login", json={"email": "admin@kkt.in", "password": PW}).json()["access_token"]
}
roles = {r["name"]: r for r in requests.get(f"{BASE}/roles?page_size=200", headers=h).json()["items"]}
if "--purge" in sys.argv:
    db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    n = db.staff_requests.update_many({"name": {"$regex": "^tscheck"}, "status": "pending"},
                                      {"$set": {"status": "rejected", "reason": "tscheck clean-up"}})  # fmt: skip
    print("withdrew pending tscheck requests", n.modified_count)
    staff = list(
        db.users.find({"name": {"$regex": "^tscheck-b3"}, "login_kind": "phone", "is_active": True}, {"_id": 0})
    )
    for u in [*staff, *[{"email": e} for e, *_ in USERS]]:
        for f in [x for x in requests.get(f"{BASE}/users?search={u['email']}", headers=h).json()["items"]
                  if x["email"] == u["email"] and x["is_active"]]:  # fmt: skip
            r = requests.patch(
                f"{BASE}/users/{f['id']}", json={"is_active": False, "version": f.get("version")}, headers=h
            )
            print("deactivated", f["name"], r.status_code)
    sys.exit(0)
if ROLE[0] not in roles:
    r = requests.post(f"{BASE}/roles", json={"name": ROLE[0], "description": "B3 staff tester", "permissions": ROLE[1]},
                      headers=h)  # fmt: skip
    assert r.status_code == 201, r.text
    roles[ROLE[0]] = r.json()
for email, name, phone, role_name in USERS:
    if not [u for u in requests.get(f"{BASE}/users?search={email}", headers=h).json()["items"] if u["email"] == email]:
        r = requests.post(f"{BASE}/users", json={"name": name, "email": email, "password": PW, "phone": phone,
                                                "role_id": roles[role_name]["id"]}, headers=h)  # fmt: skip
        assert r.status_code in (200, 201), r.text
    print(email, "role", role_name)
cc = requests.get(f"{BASE}/staff/company-code", headers=h).json()
if not cc["is_set"]:
    r = requests.put(f"{BASE}/staff/company-code", json={"digits": "0001"}, headers=h)
    assert r.status_code == 200, r.text
    cc = requests.get(f"{BASE}/staff/company-code", headers=h).json()
print("company code", cc["code"], "role id", roles[ROLE[0]]["id"])
