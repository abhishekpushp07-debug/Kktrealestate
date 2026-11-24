"""Phase 3T: simple flat types (no rooms, saleable area required, code from name), generated flats take the type's
Saleable area first, the booking's "use the type's area" sees it, and the tower's "Fill missing saleable areas" fills
only unbooked flats with no area (booked / sold never touched, one audit entry)."""

import os

import requests
from pymongo import MongoClient

from services.flat_generation import build_flat, type_area

DB = MongoClient(os.environ["MONGO_URL"])[os.environ.get("KKT_TEST_DB", "kkt_test")]


def test_type_area_order():
    assert type_area({"default_saleable_sqft": 1250, "area_values": {"super_builtup_sqft": 1400}}) == 1250
    assert type_area({"area_values": {"super_builtup_sqft": 1400}}) == 1400
    assert type_area({"areas_snapshot": [{"area_type_code": "SUPER_BUILTUP", "value_sqft": 990}]}) == 990
    assert type_area({"areas": [{"area_type_id": "x", "value_sqft": 870}]}, {"x"}) == 870
    assert type_area({"areas": [{"area_type_id": "x", "value_sqft": 870}]}) is None


def test_generated_flat_takes_saleable_area():
    ft = {
        "id": "t",
        "code": "2E",
        "bhk": 2,
        "default_saleable_sqft": 1250,
        "area_values": {},
        "base_rate_per_sqft": 4500,
        "name": "2BHK East",
        "rooms_snapshot": [],
        "areas_snapshot": [],
    }
    blk = {
        "id": "b",
        "project_id": "p",
        "company_id": "c",
        "code": "A",
        "floor_start": 1,
        "numbering_pattern": "{block}-{floor}{pos:02d}",
    }
    f = build_flat(blk, ft, 1, 1, 1, None, apply_defaults=True)
    assert f["saleable_sqft"] == 1250
    assert f["price_paise"] == 1250 * 4500 * 100  # JRN-375: ₹56,25,000
    assert build_flat(blk, ft, 1, 1, 1, None)["saleable_sqft"] == 1250  # area even without the rate defaults


def test_simple_flat_type_no_rooms(base_url, admin_headers):
    API = f"{base_url}/api"
    r = requests.post(f"{API}/master/flat-types", headers=admin_headers, json={"name": "T3T Simple 2BHK", "bhk": 2})
    assert r.status_code == 422 and r.json()["detail"] == "Enter the saleable area (sq ft)"
    body = {"name": "T3T Simple 2BHK", "bhk": 2, "default_saleable_sqft": 1250, "base_rate_per_sqft": 4500}
    r = requests.post(f"{API}/master/flat-types", headers=admin_headers, json=body)
    assert r.status_code in (200, 201), r.text
    t = r.json()
    assert t["code"] == "T3T-SIMPLE-2BHK" and t["rooms"] == []
    items = requests.get(f"{API}/master/flat-types?search=T3T Simple", headers=admin_headers).json()["items"]
    assert items[0]["saleable_sqft"] == 1250
    DB.flat_types.delete_one({"id": t["id"]})


def test_fill_missing_areas_skips_booked(base_url, admin_headers):
    API = f"{base_url}/api"
    booked = DB.flats.find_one({"is_active": True, "booking_id": {"$nin": [None, ""]}, "flat_type_id": {"$ne": None}})
    bid = booked["block_id"]
    free = list(
        DB.flats.find(
            {"block_id": bid, "is_active": True, "booking_id": {"$in": [None, ""]}, "status": "Available"}, {"_id": 0}
        ).limit(3)
    )
    keep = {f["id"]: (f.get("saleable_sqft"), f.get("super_builtup_sqft")) for f in [booked, *free]}
    try:
        DB.flats.update_many({"id": {"$in": list(keep)}}, {"$set": {"saleable_sqft": None, "super_builtup_sqft": None}})
        p = requests.get(f"{API}/blocks/{bid}/fill-areas", headers=admin_headers).json()
        assert p["booked_skipped"] >= 1 and p["will_fill"] >= len(free), p
        n_audit = DB.audit_logs.count_documents({"action": "block.fill_saleable_areas", "entity_id": bid})
        r = requests.post(f"{API}/blocks/{bid}/fill-areas", headers=admin_headers).json()
        assert r["filled"] == p["will_fill"]
        assert DB.flats.find_one({"id": booked["id"]})["saleable_sqft"] is None  # booked: never touched
        for f in free:
            assert DB.flats.find_one({"id": f["id"]})["saleable_sqft"]
        assert DB.audit_logs.count_documents({"action": "block.fill_saleable_areas", "entity_id": bid}) == n_audit + 1
        again = requests.post(f"{API}/blocks/{bid}/fill-areas", headers=admin_headers).json()
        assert again["filled"] == 0  # nothing left to fill
    finally:
        for fid, (s, b) in keep.items():
            DB.flats.update_one({"id": fid}, {"$set": {"saleable_sqft": s, "super_builtup_sqft": b}})
