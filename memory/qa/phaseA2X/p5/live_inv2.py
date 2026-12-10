"""P5 check on the live-like copy (private lab only): INV-2 Excel as a non-P5 person, default + 2 filter sets, grep P5.
python live_inv2.py PORT MONGO_URL DB > out.json"""

import io
import json
import os
import re
import sys
import uuid

import requests
from openpyxl import load_workbook
from pymongo import MongoClient

API = f"http://127.0.0.1:{sys.argv[1]}/api"
H = {"x-rate-limit-bypass": "kkt-test-bypass-local"}
db = MongoClient(sys.argv[2])[sys.argv[3]]
assert sys.argv[3] not in ("test_database", os.environ.get("DB_NAME")), "refused"
P5 = "reports.cash_vs_account.view"
PAT = re.compile(r"(?i)\bp5\b|cash|realised ₹|discount")


def login(email, pw):
    r = requests.post(f"{API}/auth/login", json={"email": email, "password": pw}, headers=H, timeout=60)
    return {**H, "Authorization": "Bearer " + r.json()["access_token"]}


adm = login("admin@kkt.in", os.environ["DEMO_PASSWORD"])
perms = {r["id"]: set(r.get("permissions") or []) for r in db.roles.find({}, {"_id": 0, "id": 1, "permissions": 1})}
real = []
for u in db.users.find({"is_active": {"$ne": False}, "email": {"$exists": True}}, {"_id": 0}):
    ps = set().union(*(perms.get(r, set()) for r in (u.get("role_ids") or [u.get("role_id")]) if r)) if perms else set()
    if "reports.inventory.view" in ps and P5 not in ps and "*" not in ps:
        real.append(u)
people = []
if real:
    u, pw = real[0], "P5check!" + uuid.uuid4().hex[:8]
    rr = requests.post(f"{API}/users/{u['id']}/reset-password", json={"new_password": pw}, headers=adm, timeout=60)
    assert rr.status_code < 300, rr.text[:300]
    people.append(("real non-P5 user (role from the copy; password reset in the lab copy only)", u["email"], pw))
role = requests.post(f"{API}/roles", headers=adm, timeout=60, json={
    "name": "P5check inventory desk " + uuid.uuid4().hex[:4],
    "permissions": ["reports.inventory.view"]}).json()  # fmt: skip
assert "id" in role, str(role)[:300]
em, pw = f"p5check.{uuid.uuid4().hex[:6]}@kkt.in", "P5check!" + uuid.uuid4().hex[:8]
ru = requests.post(f"{API}/users", headers=adm, timeout=60, json={"name": "P5 check", "email": em, "password": pw, "role_id": role["id"]})
assert ru.status_code < 300, ru.text[:300]
people.append(("synthetic non-P5 user (inventory view only)", em, pw))

flats = list(db.flats.find({}, {"_id": 0, "project_id": 1, "tower_id": 1}))
proj = sorted({f["project_id"] for f in flats if f.get("project_id")})
tow = sorted({f["tower_id"] for f in flats if f.get("tower_id")})
sets = {"default": {}, "one project": {"projects": proj[:1]}, "two towers + 2/3 BHK": {"towers": tow[:2], "flat_types": ["2 BHK", "3 BHK"]}}
out = {"real_non_p5_candidates": len(real), "people": []}
for label, email, p in people:
    h = login(email, p)
    me = requests.get(f"{API}/auth/me", headers=h, timeout=60).json()
    res = {"who": label, "sees_p5": P5 in (me.get("permissions") or []), "runs": {}}
    for name, f in sets.items():
        x = requests.post(f"{API}/powerful/inv/INV-2/export/xlsx", json={"filters": f}, headers=h, timeout=300)
        wb = load_workbook(io.BytesIO(x.content))
        flat_codes = {str(c) for ws in wb for r in ws.iter_rows(values_only=True) for c in r if re.fullmatch(r"P\d+", str(c))}
        hits, labels = [], []
        for ws in wb:
            for ri, row in enumerate(ws.iter_rows(values_only=True), 1):
                for ci, c in enumerate(row, 1):
                    s = "" if c is None else str(c)
                    if PAT.search(s):
                        data = s in flat_codes or bool(re.search(r"·\s*P\d+$", s))
                        (labels if data else hits).append([ws.title, ri, ci, s[:80]])
        js = requests.post(f"{API}/powerful/inv/INV-2", json={"filters": f}, headers=h, timeout=300).json()
        res["runs"][name] = {"status": x.status_code, "sheets": wb.sheetnames, "rows": sum(ws.max_row for ws in wb),
                             "p5_or_cash_outside_flat_names": hits, "flat_name_cells_with_P_number": len(labels),
                             "screen_account_only": js.get("account_only")}  # fmt: skip
    out["people"].append(res)
print(json.dumps(out, indent=1))
