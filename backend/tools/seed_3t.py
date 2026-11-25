"""3T tester seed (preview only, reversible). Creates three simple flat types and, in one demo tower, clears the
saleable area of 5 unbooked flats + 1 booked flat so "Fill missing saleable areas" and the booking's
"Use <area> sq ft from flat type" can be tried. `--undo` puts every area back and deletes the T3T types if unused.
Usage: python tools/seed_3t.py [BASE] [--undo | --reblank]"""

import json
import os
import sys

import requests
from pymongo import MongoClient

BASE = next((a for a in sys.argv[1:] if a.startswith("http")), "http://localhost:8001")
UNDO = "--undo" in sys.argv
STATE = "/app/memory/qa/phase3t/seed_state.json"
db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
assert os.environ["DB_NAME"] == "test_database", "preview only"
TYPES = [
    {"name": "T3T 2BHK East", "bhk": 2, "default_saleable_sqft": 1250, "base_rate_per_sqft": 4500},
    {"name": "T3T 3BHK Corner", "bhk": 3, "default_saleable_sqft": 1650, "base_price": 8200000},
    {"name": "T3T Studio", "bhk": 1, "default_saleable_sqft": 650, "base_rate_per_sqft": 5200.25},
]


def session():
    s = requests.Session()
    s.headers["X-Rate-Limit-Bypass"] = os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", "")
    t = s.post(f"{BASE}/api/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]})
    s.headers["Authorization"] = f"Bearer {t.json()['access_token']}"
    return s


def seed():
    s = session()
    me = s.get(f"{BASE}/api/auth/me").json()
    cid = me.get("company_id") or me.get("user", {}).get("company_id")
    out = {"types": [], "flats": {}}
    for t in TYPES:
        r = s.post(f"{BASE}/api/master/flat-types", json=t)
        assert r.status_code in (200, 201), r.text
        out["types"].append({"id": r.json()["id"], **t})
    for b in db.blocks.find({"company_id": cid, "is_active": True}, {"_id": 0, "id": 1, "name": 1, "project_id": 1}):
        q = {"block_id": b["id"], "is_active": True, "saleable_sqft": {"$ne": None}}
        booked = db.flats.find_one({**q, "booking_id": {"$nin": [None, ""]}}, {"_id": 0})
        free = list(db.flats.find({**q, "booking_id": {"$in": [None, ""]}, "status": "Available"}, {"_id": 0}).limit(5))
        if booked and len(free) == 5:
            break
    for f in [booked, *free]:
        out["flats"][f["id"]] = {
            "flat_number": f["flat_number"],
            "booked": f is booked,
            "saleable_sqft": f.get("saleable_sqft"),
            "super_builtup_sqft": f.get("super_builtup_sqft"),
        }
    db.flats.update_many(
        {"id": {"$in": list(out["flats"])}}, {"$set": {"saleable_sqft": None, "super_builtup_sqft": None}}
    )
    out["tower"] = {"id": b["id"], "name": b["name"], "project_id": b["project_id"]}
    with open(STATE, "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(out, indent=1))


def _filled_by_tower_fill(st: dict) -> dict:
    """Area each seeded flat got from "Fill missing saleable areas" (the block.fill_saleable_areas audit entries)."""
    out = {}
    for a in db.audit_logs.find({"action": "block.fill_saleable_areas", "entity_id": st["tower"]["id"]}, {"_id": 0}):
        for f in (a.get("after") or {}).get("filled") or []:
            out[f["flat_id"]] = (f["saleable_sqft"], a["id"])
    return out


def undo(reblank: bool = False):
    """Puts each seeded flat back (--undo: its real area; --reblank: empty again, so the tester can Confirm again).
    A flat is touched only if its area is still empty or still the one the tower fill wrote — any other edit is kept.
    The fill's audit entry stays (the audit trail is append-only); its id is printed as the one reversed."""
    with open(STATE) as fh:
        st = json.load(fh)
    filled, reversed_audits, kept = _filled_by_tower_fill(st), set(), []
    for fid, v in st["flats"].items():
        cur = db.flats.find_one({"id": fid}, {"_id": 0, "saleable_sqft": 1})
        by_fill = filled.get(fid)
        if cur["saleable_sqft"] in (None, v["saleable_sqft"]) or (by_fill and cur["saleable_sqft"] == by_fill[0]):
            area = (None, None) if reblank else (v["saleable_sqft"], v["super_builtup_sqft"])
            db.flats.update_one({"id": fid}, {"$set": {"saleable_sqft": area[0], "super_builtup_sqft": area[1]}})
            if by_fill:
                reversed_audits.add(by_fill[1])
        else:
            kept.append(v["flat_number"])
    if not reblank:
        for t in st["types"]:
            if not db.flats.count_documents({"flat_type_id": t["id"]}):
                db.flat_types.delete_one({"id": t["id"]})
    print("reblanked" if reblank else "undone", len(st["flats"]) - len(kept), "flats; kept (edited by hand):", kept)
    print("fill audit entries reversed (kept in the trail):", sorted(reversed_audits))


undo(reblank="--reblank" in sys.argv) if UNDO or "--reblank" in sys.argv else seed()
