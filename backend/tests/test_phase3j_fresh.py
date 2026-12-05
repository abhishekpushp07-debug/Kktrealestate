"""Phase 3J-D: Start fresh on a scratch copy (counts → typed confirm → backup first → purge) + 3J revision via split."""

import os
import sys
import uuid

import requests
from pymongo import MongoClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from tests.conftest import BASE  # noqa: E402
from tests.test_phase3j_api import _costed, _get, _price  # noqa: E402

API = f"{BASE}/api"


def test_start_fresh_purge_on_scratch_copy():
    import asyncio

    from motor.motor_asyncio import AsyncIOMotorClient

    from services import start_fresh as SF

    src = os.environ.get("KKT_TEST_DB", "kkt_test")
    name = f"kkt_sf_{uuid.uuid4().hex[:8]}"
    cli = MongoClient(os.environ["MONGO_URL"])
    assert name != "test_database"
    copied = {}
    for c in (
        "bookings",
        "payments",
        "demands",
        "ledger_entries",
        "flats",
        "parking_slots",
        "leads",
        "customers",
        "blocks",
        "projects",
    ):
        docs = list(cli[src][c].find({}).limit(400))
        copied[c] = len(docs)  # what was copied (other tests may add customers to the source meanwhile)
        if docs:
            cli[name][c].insert_many(docs)
    try:

        async def go():
            d = AsyncIOMotorClient(os.environ["MONGO_URL"])[name]
            before = await SF.counts(d)
            await SF.purge(d)
            return before, await SF.counts(d)

        before, after = asyncio.new_event_loop().run_until_complete(go())
        assert before["bookings"] > 0
        assert after["bookings"] == 0 and after["flats_to_available"] == 0
        assert all(v == 0 for k, v in after.items())
        assert cli[name].customers.count_documents({}) == copied["customers"]
        assert cli[name].flats.count_documents({"booking_id": {"$nin": [None, ""]}}) == 0
        assert cli[name].leads.count_documents({}) > 0
        for b in cli[name].blocks.find({}, {"id": 1, "unit_counts": 1}):  # banner counts follow the flats
            raw = cli[name].flats.count_documents(
                {"block_id": b["id"], "is_active": True, "status": {"$in": ["Booked", "Sold"]}}
            )
            assert (b["unit_counts"].get("booked", 0) + b["unit_counts"].get("sold", 0)) == raw == 0
    finally:
        cli.drop_database(name)


def test_start_fresh_refuses_without_typed_confirm_and_non_super(admin_headers):
    r = requests.post(f"{API}/admin/start-fresh", json={"confirm": "delete", "reason": "test"}, headers=admin_headers)
    assert r.status_code in (403, 422)
    if r.status_code == 422:
        assert r.json()["code"] == "CONFIRM_MISMATCH"
    c = requests.get(f"{API}/admin/start-fresh", headers=admin_headers)
    assert c.status_code in (200, 403)
    if c.status_code == 200:
        assert c.json()["confirm_text"] == "DELETE ALL BOOKINGS" and "bookings" in c.json()["counts"]


def test_3j_revision_moves_split_and_gst_follows(admin_headers):
    h = admin_headers
    f, c = _costed(h)
    a = f["saleable_sqft"]
    cust = _get(h, "/customers?page_size=1")["items"][0]
    p = _price(f, a, 0)
    p["discount_rate"] = 0
    r = requests.post(
        f"{API}/bookings",
        json={"flat_id": f["id"], "customer_id": cust["id"], "booking_date": "2026-01-15", "price": p},
        headers={**h, "Idempotency-Key": str(uuid.uuid4())},
        timeout=30,
    )
    assert r.status_code in (200, 201), r.text
    bk = _get(h, f"/bookings/{r.json()['id']}")
    fp = bk["pricing"]["price"]["total_before_gst"]
    cash = fp - 4500000  # account exactly ₹45,00,000 → auto 1 %
    r = requests.post(
        f"{API}/bookings/{bk['id']}/agreement-revisions",
        json={"cash_agreed": cash, "account_agreed": 4500000, "reason": "cash-heavy", "version": bk["version"]},
        headers=h,
        timeout=30,
    )
    assert r.status_code == 200, r.text
    nb = _get(h, f"/bookings/{bk['id']}")
    g = nb["pricing"]["price"]["gst_account"]
    assert g["percent"] == 1 and g["amount"] == 45000
    agr = next(x for x in nb["other_charges"] if x["code"] == "AGR_GST")
    assert agr["total_paise"] >= 45000 * 100
    r = requests.post(
        f"{API}/bookings/{bk['id']}/agreement-revisions",
        json={"cash_agreed": cash, "account_agreed": 4500001, "reason": "bad split", "version": nb["version"]},
        headers=h,
        timeout=30,
    )
    assert r.status_code == 422 and r.json()["code"] == "SPLIT_MISMATCH"
