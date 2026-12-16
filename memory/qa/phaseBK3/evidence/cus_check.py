"""A2X/BK3 lab (read-only): CUS-1 drill bill total vs customer statement bill, for every billed customer (or one).
python cus_check.py PORT [CUSTOMER_ID] → JSON lines of mismatches + a summary line."""

import json
import os
import sys

import requests

API = f"http://127.0.0.1:{sys.argv[1]}/api"
H = {"x-rate-limit-bypass": os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", "kkt-test-bypass-local")}
tok = requests.post(f"{API}/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]}, headers=H).json()
H["Authorization"] = f"Bearer {tok['access_token']}"
r = requests.post(f"{API}/powerful/cus/CUS-1", json={"filters": {}}, headers=H, timeout=300).json()
rows = [x for x in r["customers"] if x["billed"]]
if len(sys.argv) > 2:
    rows = [x for x in r["customers"] if x["customer_id"] == sys.argv[2]]
first = next((x["customer_id"] for x in r["customers"] if x["billed"]), None)
bad = 0
for c in rows:
    d = requests.post(f"{API}/powerful/cus/CUS-1/drill", json={"filters": {}, "by": "customer", "id": c["customer_id"]}, headers=H, timeout=120).json()
    st = requests.get(f"{API}/reports/v3/customer-statement", params={"customer": c["customer_id"]}, headers=H, timeout=120).json()
    drill, stmt = sum(x["bill"] for x in d["rows"]), st["totals"]["bill"]
    if not (drill == stmt == c["billed"]) or len(sys.argv) > 2:
        bad += drill != stmt or stmt != c["billed"]
        print(json.dumps({"customer_id": c["customer_id"], "name": c.get("name"), "code": c.get("customer_code"), "cus1_billed": c["billed"], "drill": drill, "statement": stmt}))
print(json.dumps({"billed_customers": len(rows), "mismatches": bad, "first_billed": first}))
