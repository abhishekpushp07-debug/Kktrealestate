"""R12b-K JRN-1120/1148 (lab): as the KKT admin, the website's main pages and money reads on a lab server; status of each.
python pages.py BASE DB OUT.json  (a scratch copy only)"""

import json
import os
import sys

import httpx
from pymongo import MongoClient

base, dbn, out = sys.argv[1:4]
assert dbn != "test_database" and "127.0.0.1" in base
db = MongoClient(os.environ["MONGO_URL"])[dbn]
H = {"X-Rate-Limit-Bypass": "kkt-test-bypass-local"}
c = httpx.Client(base_url=base, headers=H, timeout=600)
r = c.post("/api/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]})
c.headers["Authorization"] = f"Bearer {r.json()['access_token']}"
co = {"id": db.users.find_one({"email": "admin@kkt.in"})["company_id"]}
p = db.payments.find_one({"company_id": co.get("id"), "status": "Cleared"}, sort=[("receipt_number", 1)])
b = db.bookings.find_one({"id": p["booking_id"]})
res = {}
for path in ["/api/home/bundle", "/api/dashboard/home", "/api/bookings", f"/api/bookings/{b['id']}", f"/api/bookings/{b['id']}/ledger",
             "/api/customers", f"/api/customers/{b['customer_id']}", "/api/reports/outstanding", "/api/universal/meta",
             "/api/universal/hub-figures", f"/api/payments/{p['id']}/receipt.pdf"]:  # fmt: skip
    x = c.get(path)
    res[path.replace(b["id"], "<b>").replace(b["customer_id"], "<c>").replace(p["id"], "<p>")] = [x.status_code, x.headers.get("content-type", "")[:24], len(x.content)]
meta = c.get("/api/universal/meta").json()
ps = meta.get("presets") or {}
pk = next(iter(ps)) if isinstance(ps, dict) else ps[0].get("key")
x = c.post("/api/universal/run", json={"preset": pk, "filters": {}})
res[f"POST /api/universal/run {pk}"] = [x.status_code, x.headers.get("content-type", "")[:24], len(x.content)]
bad = {k: v for k, v in res.items() if v[0] != 200}
json.dump({"pages": res, "bad": bad, "PASS": not bad}, open(out, "w"), indent=1)
print(json.dumps({"n": len(res), "bad": bad, "PASS": not bad}))
