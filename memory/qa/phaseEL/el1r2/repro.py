import sys, json, time, httpx
sys.path.insert(0, "/app/backend/e1_tests")
from _el import TS, OWNER, LOCK, UNLOCK, ensure_codes, staff, BASE
from conftest import _pw
from pymongo import MongoClient
import os

env = dict(l.strip().split("=", 1) for l in open("/app/backend/.env") if "=" in l and not l.startswith("#"))
d = MongoClient(env["MONGO_URL"].strip('"'))[env["DB_NAME"].strip('"')]
kkt = d.platform_settings.find_one({"key": "home_company_id"}, {"_id": 0, "value": 1}) or {}
ts = d.companies.find_one({"company_code": "TS7101"}, {"_id": 0, "id": 1, "status": 1})
print("TS company", ts, "home", kkt)
print("phones in other companies:", [(u.get("company_id") == ts["id"], u.get("pin_phone")) for u in d.users.find(
    {"pin_phone": {"$in": [TS[1], "9876571999"]}}, {"_id": 0, "company_id": 1, "pin_phone": 1})])

out = []
ensure_codes()
for i in range(int(sys.argv[1]) if len(sys.argv) > 1 else 4):
    jar = httpx.Client(base_url=BASE, timeout=60)
    a = jar.post("/auth/login", json={"email": "admin@kkt.in", "password": _pw()})
    row = {"i": i, "kkt_admin_login": a.status_code, "kkt_cookies": sorted(jar.cookies.keys())}
    r = staff("", "", LOCK); row["lock"] = r.status_code
    row["ts_clean"] = staff(*TS).status_code
    row["ts_with_kkt_cookie"] = jar.post("/auth/staff/login", json=dict(zip(("code", "phone", "pin"), TS))).status_code
    row["ts_codes"] = [staff("TS7101", "9876571999", p).status_code for p in (LOCK, UNLOCK)]
    rf = jar.post("/auth/refresh", headers={"X-CSRF-Token": jar.cookies.get("csrf_token") or ""})
    row["kkt_cookie_refresh"] = (rf.status_code, rf.json().get("code") if rf.content else None)
    r = staff("", "", UNLOCK); row["unlock"] = (r.status_code, r.json().get("unlocked"))
    row["ts_after"] = staff(*TS).status_code
    out.append(row); print(json.dumps(row))
    jar.close()
print("TS status end", d.companies.find_one({"company_code": "TS7101"}, {"_id": 0, "status": 1}),
      "KKT locked end", d.companies.count_documents({"status": "Locked"}))
