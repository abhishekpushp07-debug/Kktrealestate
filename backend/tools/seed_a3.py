"""A3-5 tscheck-a3 fixture (preview only, idempotent, purgeable with --purge). In one tower of Shree Ganesh Heights:
one flat held by another user (sales), one Blocked, one Not for sale, one hold expiring within 7 days, one landowner
unit. Parking allotted + free already exist and are only reported. Every change goes through the API (audited)."""

import json
import os
import sys
import uuid

import requests
from pymongo import MongoClient

BASE = os.environ.get("SEED_BASE", "http://localhost:8001")
TAG = "tscheck-a3"
db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]


def login(email):
    s = requests.Session()
    s.headers["X-Rate-Limit-Bypass"] = os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", "")
    t = s.post(f"{BASE}/api/auth/login", json={"email": email, "password": os.environ["DEMO_PASSWORD"]}).json()
    s.headers["Authorization"] = f"Bearer {t['access_token']}"
    return s


def post(s, path, body):
    r = s.post(f"{BASE}/api{path}", json=body, headers={"Idempotency-Key": str(uuid.uuid4())})
    assert r.status_code in (200, 201), (path, r.status_code, r.text[:300])
    return r.json()


admin, sales = login("admin@kkt.in"), login("sales@kkt.in")
proj = db.projects.find_one({"name": "Shree Ganesh Heights"}, {"_id": 0, "id": 1})
blk = db.blocks.find_one({"project_id": proj["id"], "name": "Tower B"}, {"_id": 0, "id": 1, "name": 1})
cats = {c["code"]: c["id"] for c in db.allocation_categories.find({}, {"_id": 0, "code": 1, "id": 1})}
mine = {f["id"]: f for f in db.flats.find({"block_id": blk["id"], "$or": [{"status_reason": {"$regex": f"^{TAG}"}},
                                                                        {"hold.note": {"$regex": f"^{TAG}"}},
                                                                        {"a3_landowner_note": TAG}]}, {"_id": 0})}  # fmt: skip

if "--purge" in sys.argv:
    ids = list(mine)
    if ids:
        post(admin, "/inventory/status", {"flat_ids": ids, "status": "Available", "reason": "a3 fixture purge"})
        land = [i for i, f in mine.items() if f.get("allocation_category_code") == "LANDOWNER"]
        if land:
            post(admin, "/inventory/bulk", {"flat_ids": land, "action": "set_category", "category_id": cats["BUILDER"],
                                            "note": "a3 fixture purge"})  # fmt: skip
        db.flats.update_many({"id": {"$in": ids}}, {"$unset": {"a3_landowner_note": ""}})
    print(json.dumps({"purged": len(ids)}))
    sys.exit(0)

if not mine:
    free = [f for f in db.flats.find({"block_id": blk["id"], "status": "Available", "allocation_category_code": {"$in": [None, "BUILDER"]},
                                      "display_override": {"$ne": True}}, {"_id": 0}).sort("flat_number", 1)][:5]  # fmt: skip
    a, b, c, d, e = (f["id"] for f in free)
    post(
        sales, "/inventory/status", {"flat_ids": [a], "status": "Hold", "hold_days": 15, "note": f"{TAG} held by sales"}
    )
    post(admin, "/inventory/status", {"flat_ids": [b], "status": "Blocked", "reason": f"{TAG} blocked for site office"})
    post(admin, "/inventory/status", {"flat_ids": [c], "status": "Not for sale", "reason": f"{TAG} owner keeps"})
    post(admin, "/inventory/status", {"flat_ids": [d], "status": "Hold", "hold_days": 3, "note": f"{TAG} expires soon"})
    post(
        admin,
        "/inventory/bulk",
        {"flat_ids": [e], "action": "set_category", "category_id": cats["LANDOWNER"], "note": TAG},
    )
    db.flats.update_one({"id": e}, {"$set": {"a3_landowner_note": TAG}})  # purge marker only
    mine = {f["id"]: f for f in db.flats.find({"id": {"$in": [a, b, c, d, e]}}, {"_id": 0})}

pk = {
    s: db.parking_slots.count_documents({"project_id": proj["id"], "status": s})
    for s in ("Allotted", "Attached", "Available")
}
print(json.dumps({"tower": blk["name"], "flats": {f["flat_number"]: [f["status"], f.get("allocation_category_code"),
                                                                     (f.get("hold") or {}).get("expires_at")] for f in mine.values()},
                  "parking": pk}, indent=1))  # fmt: skip
