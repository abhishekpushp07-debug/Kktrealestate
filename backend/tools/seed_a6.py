"""A6 tscheck-a6 fixture (preview only, idempotent; --purge removes it). A tscheck project with two rate cards:
v1 activated, then v2 activated (v1 → Superseded) and applied, so SAL-3 Price changes shows one change per flat type.
No real project is touched; the project has no towers or flats (applied to 0 flats)."""

import os
import sys
import uuid

import requests
from pymongo import MongoClient

API = os.environ.get("SEED_BASE", "http://localhost:8001") + "/api"
db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
tok = requests.post(f"{API}/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]}).json()
H = {"Authorization": f"Bearer {tok['access_token']}"}
NAME = "tscheck-a6 Project"


def call(method, path, body=None):
    r = requests.request(method, f"{API}{path}", json=body, headers={**H, "Idempotency-Key": str(uuid.uuid4())})
    assert r.status_code in (200, 201), (path, r.status_code, r.text[:300])
    return r.json()


if "--purge" in sys.argv:
    p = db.projects.find_one({"name": NAME}, {"_id": 0, "id": 1})
    if p:
        print("rate cards", db.rate_cards.delete_many({"project_id": p["id"]}).deleted_count,
              "project", db.projects.delete_many({"id": p["id"]}).deleted_count)  # fmt: skip
    sys.exit()
p = db.projects.find_one({"name": NAME}, {"_id": 0, "id": 1}) or call(
    "POST", "/projects", {"name": NAME, "code": "TSA6"}
)
pid = p["id"]
types = [t["id"] for t in db.flat_types.find({}, {"_id": 0, "id": 1}).sort("name", 1).limit(2)]
cards = list(db.rate_cards.find({"project_id": pid}, {"_id": 0, "id": 1, "name": 1, "status": 1}))
if not cards:
    v1 = call("POST", f"/projects/{pid}/rate-cards", {"name": "tscheck-a6 v1", "effective_from": "2026-11-01",
                                                      "rates": [{"flat_type_id": t, "rate_per_sqft": 5000 + 200 * i}
                                                                for i, t in enumerate(types)]})  # fmt: skip
    call("POST", f"/projects/{pid}/rate-cards/{v1['id']}/activate")
    v2 = call("POST", f"/projects/{pid}/rate-cards", {"name": "tscheck-a6 v2", "effective_from": "2026-11-29",
                                                      "rates": [{"flat_type_id": t, "rate_per_sqft": 5250 + 200 * i}
                                                                for i, t in enumerate(types)]})  # fmt: skip
    call("POST", f"/projects/{pid}/rate-cards/{v2['id']}/activate")
    call("POST", f"/projects/{pid}/rate-cards/{v2['id']}/apply")
for c in db.rate_cards.find({"project_id": pid}, {"_id": 0, "name": 1, "status": 1, "activated_at": 1, "applied_at": 1,
                                                 "applied_count": 1, "rates.rate_per_sqft": 1}).sort("activated_at", 1):  # fmt: skip
    print(c)
