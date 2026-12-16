"""Pocket R2: concurrent booking saves in one tower never abort on the shared counters (tower/project unit counts and
the report-refresh stamp now move right after the commit), the counts stay exact and the stamp still moves."""

import concurrent.futures as cf
import uuid
from datetime import date

import requests

from tests.conftest import BASE
from tests.flat_claims import own_flats
from tests.test_phase_a1a_powerful import _db

API = f"{BASE}/api"


def test_concurrent_saves_in_one_tower_all_succeed_and_counts_stay_exact(admin_headers):
    db, n = _db(), 12
    flats = own_flats(API, admin_headers, n)
    cust = requests.get(f"{API}/customers", headers=admin_headers, params={"page_size": 20}, timeout=30).json()["items"]
    stamp0 = sum(v for k, v in (db.cache_stamps.find_one({"_id": flats[0].get("company_id") or "-"}) or {}).items()
                 if k != "_id" and isinstance(v, int))  # fmt: skip

    def book(i):
        f, price = flats[i], flats[i]["price"]
        body = {"flat_id": f["id"], "customer_id": cust[i % len(cust)]["id"], "booking_date": date.today().isoformat(),
                "agreement_value": price, "cash_agreed": round(price * 0.6, 2),
                "account_agreed": round(price - round(price * 0.6, 2), 2)}  # fmt: skip
        r = requests.post(f"{API}/bookings", json=body, timeout=120,
                          headers={**admin_headers, "Idempotency-Key": str(uuid.uuid4())})  # fmt: skip
        return r.status_code, r.text[:200]

    with cf.ThreadPoolExecutor(n) as ex:
        res = list(ex.map(book, range(n)))
    assert all(s in (200, 201) for s, _ in res), [x for x in res if x[0] not in (200, 201)]
    blk = db.blocks.find_one({"id": flats[0]["block_id"]}, {"_id": 0, "unit_counts": 1})
    statuses = [f["status"] for f in db.flats.find({"block_id": flats[0]["block_id"]}, {"_id": 0, "status": 1})]
    assert blk["unit_counts"].get("booked", 0) == statuses.count("Booked") == n
    assert blk["unit_counts"].get("available", 0) == statuses.count("Available")
    stamp1 = sum(v for k, v in (db.cache_stamps.find_one({"_id": flats[0].get("company_id") or "-"}) or {}).items()
                 if k != "_id" and isinstance(v, int))  # fmt: skip
    assert stamp1 > stamp0  # the report-refresh stamp still moved for the saves
