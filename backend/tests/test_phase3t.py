"""Phase 3T: simple flat types (no rooms, saleable area required, code from name), generated flats take the type's
Saleable area first, the booking's "use the type's area" sees it, and the tower's "Fill missing saleable areas" fills
only unbooked flats with no area (booked / sold never touched, one audit entry)."""

import os

import requests
from pymongo import MongoClient

from services.flat_area import type_area
from services.flat_generation import build_flat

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


def test_fill_keeps_non_default_status_and_never_prices(base_url, admin_headers):
    """'review' stays 'review'; 'pending' with no price stays 'pending'; 'pending' with a price → 'ready'.
    price_paise / cost / cost_summary_paise are byte-identical after the fill."""
    API = f"{base_url}/api"
    booked = DB.flats.find_one({"is_active": True, "booking_id": {"$nin": [None, ""]}, "flat_type_id": {"$ne": None}})
    bid = booked["block_id"]
    free = list(
        DB.flats.find(
            {"block_id": bid, "is_active": True, "booking_id": {"$in": [None, ""]}, "status": "Available"}, {"_id": 0}
        ).limit(3)
    )
    assert len(free) == 3
    keys = ("saleable_sqft", "super_builtup_sqft", "pricing_status", "price_paise", "cost", "cost_summary_paise")
    keep = {f["id"]: {k: f.get(k) for k in keys} for f in free}
    review, unpriced, priced = free
    try:
        DB.flats.update_many({"id": {"$in": list(keep)}}, {"$set": {"saleable_sqft": None, "super_builtup_sqft": None}})
        DB.flats.update_one({"id": review["id"]}, {"$set": {"pricing_status": "review", "price_paise": 500000000}})
        DB.flats.update_one(
            {"id": unpriced["id"]},
            {"$set": {"pricing_status": "pending", "price_paise": None, "cost": None, "cost_summary_paise": None}},
        )
        DB.flats.update_one({"id": priced["id"]}, {"$set": {"pricing_status": "pending", "price_paise": 400000000}})
        money = {i: {k: DB.flats.find_one({"id": i}).get(k) for k in keys[3:]} for i in keep}
        r = requests.post(f"{API}/blocks/{bid}/fill-areas", headers=admin_headers)
        assert r.status_code == 200, r.text
        after = {i: DB.flats.find_one({"id": i}) for i in keep}
        assert all(after[i]["saleable_sqft"] for i in keep)
        assert after[review["id"]]["pricing_status"] == "review"
        assert after[unpriced["id"]]["pricing_status"] == "pending"  # no price, no cost → never ready
        assert after[priced["id"]]["pricing_status"] == "ready"
        for i in keep:
            assert {k: after[i].get(k) for k in keys[3:]} == money[i]
    finally:
        for fid, v in keep.items():
            DB.flats.update_one({"id": fid}, {"$set": v})


def test_apply_type_defaults_creates_cost_record_and_skips_booked(base_url, admin_headers):
    API = f"{base_url}/api"
    ft = DB.flat_types.find_one({"is_active": True, "base_rate_per_sqft": {"$gt": 0}}, {"_id": 0, "id": 1})
    free = DB.flats.find_one(
        {"is_active": True, "booking_id": {"$in": [None, ""]}, "status": "Available", "flat_type_id": ft["id"]}
    )
    booked = DB.flats.find_one({"is_active": True, "booking_id": {"$nin": [None, ""]}})
    keep = {f["id"]: f for f in (free, booked)}
    try:
        DB.flats.update_one({"id": free["id"]}, {"$unset": {"cost": "", "cost_ready": "", "cost_summary_paise": ""}})
        r = requests.post(
            f"{API}/flats/bulk-edit",
            headers=admin_headers,
            json={"flat_ids": [free["id"], booked["id"]], "apply_type_defaults": True},
        ).json()
        assert r["updated"] == 1 and r["skipped_note"] == "1 booked flat skipped", r
        f = DB.flats.find_one({"id": free["id"]})
        assert f["cost"]["flat"]["mode"] == "per_sqft" and f["cost_ready"] is True
        assert f["cost"]["parking"] is None and f["cost"]["others"] == []
        c = requests.get(f"{API}/flat-cost/{free['id']}", headers=admin_headers).json()
        assert c["ready"] and c["totals"]["flat"] * 100 == f["price_paise"]  # cost record == price_paise
        again = requests.post(f"{API}/flats/{free['id']}/apply-type-defaults", headers=admin_headers)
        assert again.status_code == 409 and again.json()["code"] == "ALREADY_PRICED"  # never overwritten
        assert DB.flats.find_one({"id": booked["id"]})["version"] == booked["version"]
    finally:
        for fid, doc in keep.items():
            DB.flats.replace_one({"id": fid}, doc)
