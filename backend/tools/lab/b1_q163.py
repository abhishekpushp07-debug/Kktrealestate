"""B1 Q-163 on any served DB: Open → Save with no change is byte-identical for EVERY role (raw Mongo doc compared).
python tools/lab/b1_q163.py --base http://127.0.0.1:8077 --db kkt_b1_r2"""

import argparse
import os

import requests
from pymongo import MongoClient

ap = argparse.ArgumentParser()
ap.add_argument("--base", required=True)
ap.add_argument("--db", required=True)
x = ap.parse_args()
B = x.base + "/api"
s = requests.Session()
s.headers["Authorization"] = (
    "Bearer "
    + s.post(f"{B}/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]}).json()[
        "access_token"
    ]
)
m = MongoClient(os.environ["MONGO_URL"])[x.db]
bad, n = [], 0
for r in s.get(f"{B}/roles?page_size=200").json()["items"]:
    before = m.roles.find_one({"id": r["id"]})
    res = s.put(
        f"{B}/roles/{r['id']}/sections", json={"permissions": r["permissions"], "version": r.get("version") or 0}
    )
    n += 1
    if res.status_code != 200 or res.json().get("changed") is not False or m.roles.find_one({"id": r["id"]}) != before:
        bad.append((r["name"], res.status_code))
audits = m.audit_logs.count_documents({"action": "role.section_access"})
print(f"Q-163 on {x.db}: {n} roles, {len(bad)} not byte-identical {bad} · role.section_access audits written: {audits}")
