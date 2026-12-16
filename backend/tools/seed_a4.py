"""A4 tscheck-a4 fixture (preview only, idempotent, purgeable with --purge). One tscheck tower in Shree Ganesh Heights,
with no flats sold, so no money moves. Through the audited API:
- stage 1: planned today, completed today, on time;
- stage 2: pending, planned 40 days ago, then re-planned to 20 days ago (running late, re-planned once);
- stage 3: no planned date ("Not yet scheduled").
Stage completion happens on this tscheck tower only."""

import os
import sys
import uuid
from datetime import date, timedelta

import requests
from pymongo import MongoClient

BASE = os.environ.get("SEED_BASE", "http://localhost:8001")
API = f"{BASE}/api"
NAME, CODE = "tscheck-a4 Tower", "TA4"
db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
tok = requests.post(f"{API}/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]}).json()
H = {"Authorization": f"Bearer {tok['access_token']}"}


def call(method, path, body=None):
    r = requests.request(method, f"{API}{path}", json=body, headers={**H, "Idempotency-Key": str(uuid.uuid4())})
    assert r.status_code in (200, 201, 204), (path, r.status_code, r.text[:300])
    return r.json() if r.content else {}


proj = db.projects.find_one({"name": "Shree Ganesh Heights"}, {"_id": 0, "id": 1})
blk = db.blocks.find_one({"project_id": proj["id"], "name": NAME, "is_active": {"$ne": False}}, {"_id": 0})

if "--purge" in sys.argv:
    if blk:  # no block-delete API: retire the tscheck tower and its flats (no bookings ever touch it)
        db.blocks.update_one({"id": blk["id"]}, {"$set": {"is_active": False}})
        db.flats.update_many({"block_id": blk["id"]}, {"$set": {"is_active": False}})
    print("purged" if blk else "nothing to purge")
    sys.exit(0)

today = date.today()
if not blk:
    ref = db.blocks.find_one({"project_id": proj["id"], "is_active": {"$ne": False}}, {"_id": 0, "block_type_id": 1})
    ft = requests.get(f"{API}/master/flat-types", headers=H, params={"page_size": 100}).json()["items"][0]["id"]
    blk = call("POST", "/blocks", {"project_id": proj["id"], "block_type_id": ref["block_type_id"], "name": NAME,
                                    "code": CODE, "floors": 2, "flats_per_floor": 2,
                                    "position_flat_types": [{"position": i, "flat_type_id": ft} for i in (1, 2)]})  # fmt: skip
assert requests.get(f"{API}/blocks/{blk['id']}/construction", headers=H).status_code == 200  # materialises stages
stages = sorted(db.blocks.find_one({"id": blk["id"]})["construction_stages"], key=lambda s: s["seq"])
s1, s2, s3 = stages[:3]
if s1.get("status") != "Completed":
    call(
        "PATCH",
        f"/blocks/{blk['id']}/construction/stages/{s1['stage_id']}/planned-date",
        {"planned_date": today.isoformat()},
    )
    call("POST", f"/blocks/{blk['id']}/construction/stage", {"stage_id": s1["stage_id"], "completed_on": today.isoformat(),
                                                             "notes": "tscheck-a4 on time"})  # fmt: skip
if not s2.get("planned_date"):
    for d in (40, 20):
        call("PATCH", f"/blocks/{blk['id']}/construction/stages/{s2['stage_id']}/planned-date",
             {"planned_date": (today - timedelta(days=d)).isoformat()})  # fmt: skip
now = {
    s["stage_id"]: s
    for s in db.blocks.find_one({"id": blk["id"]}, {"_id": 0, "construction_stages": 1})["construction_stages"]
}
for s in (s1, s2, s3):
    x = now[s["stage_id"]]
    print(
        f"{x['seq']}. {x['name']}: {x.get('status')} planned={x.get('planned_date')} completed={x.get('completed_on')}"
    )
print("tower", blk["id"])
