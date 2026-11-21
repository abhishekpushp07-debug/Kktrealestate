"""Phase 3IR — independent review fixes (REQ-425…437). Each test fails on the code before the fix."""

import asyncio
import os
import sys
import time

import pytest
import requests

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from tests.conftest import BASE  # noqa: E402

ROOT = BASE.rsplit("/api", 1)[0] if BASE.endswith("/api") else BASE


def _run(coro):
    return asyncio.get_event_loop_policy().new_event_loop().run_until_complete(coro)


def test_preflight_from_foreign_origin_has_no_cors_header_at_all():  # REQ-425
    r = requests.options(
        f"{ROOT}/api/health",
        headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "GET"},
        timeout=10,
    )
    assert r.status_code == 400
    assert not [h for h in r.headers if h.lower().startswith("access-control-")], dict(r.headers)


def test_health_shows_pool_max_min_without_secrets():  # REQ-426
    h = requests.get(f"{ROOT}/api/health", timeout=10).json()
    assert set(h["db_pool"]) == {"max", "min"} and h["db_pool"]["max"] >= h["db_pool"]["min"] >= 0
    assert "mongodb" not in str(h).lower()


def test_transaction_detection_retries_until_confirmed(monkeypatch):  # REQ-427
    import uow

    calls = []

    async def flaky(*a, **k):
        calls.append(1)
        if len(calls) < 3:
            raise TimeoutError("slow start")
        return {"setName": "rs0"}

    class Client:  # client.admin is a new object per access: replace the client itself
        class admin:  # noqa: N801
            command = staticmethod(flaky)

    monkeypatch.setattr(uow, "client", Client)
    monkeypatch.setattr(
        uow, "STATE", {"transactions": False, "mode": "not confirmed yet", "confirmed": False, "attempts": 0}
    )
    assert uow.STATE["mode"] == "not confirmed yet"
    _run(uow.detect_until_confirmed(first_delay=0.01))
    assert len(calls) == 3 and uow.STATE["confirmed"] and uow.STATE["mode"] == "multi-document-transaction"


def test_expected_transaction_mode_gates_readiness(monkeypatch):  # REQ-428
    import uow

    monkeypatch.setattr(uow, "STATE", {**uow.STATE, "mode": "ordered-writes+compensation"})
    monkeypatch.delenv("KKT_EXPECT_TRANSACTIONS", raising=False)
    assert uow.expected_mode_ok()  # default (preview): off
    monkeypatch.setenv("KKT_EXPECT_TRANSACTIONS", "1")
    assert not uow.expected_mode_ok()
    monkeypatch.setattr(uow, "STATE", {**uow.STATE, "mode": "multi-document-transaction"})
    assert uow.expected_mode_ok()


def test_redis_budget_is_reserved_before_use_across_processes(monkeypatch):  # REQ-429
    from services import cache

    class Usage:
        n = 0

        async def find_one_and_update(self, q, u, **k):
            Usage.n += u["$inc"]["commands"]
            return {"commands": Usage.n}

    class FakeDb:
        redis_usage = Usage()

    monkeypatch.setattr(cache, "db", FakeDb())
    monkeypatch.setattr(cache, "_redis", object())
    monkeypatch.setitem(cache.STATE, "down_until", 0.0)
    cap, used = cache.DAILY_CAP, 0

    async def one_process_spends_until_capped():
        nonlocal used
        q = {"day": None, "left": 0}
        monkeypatch.setattr(cache, "_quota", q)
        cache.STATE.pop("capped_day", None)
        while await cache._budget_ok():
            await cache._count()
            used += 1

    for _ in range(4):  # four processes share one day's cap, each with its own in-memory quota
        _run(one_process_spends_until_capped())
    assert used <= cap * 1.01, (used, cap)
    assert used >= cap * 0.99, (used, cap)


def test_result_too_large_for_shared_cache_is_recorded(monkeypatch):  # REQ-432
    from services import cache

    monkeypatch.setattr(cache, "TOO_LARGE", {})
    cache.too_large("rep:bills-raised:abc", 2_000_000)
    assert cache.TOO_LARGE["rep:bills-raised"]["bytes"] == 2_000_000


def test_long_money_operation_renews_its_booking_lease(monkeypatch):  # REQ-431
    from services import booking_lock

    class Locks:
        renewed = 0

        async def update_one(self, q, u, upsert=False):
            if "owner" in q:
                Locks.renewed += 1

        async def delete_one(self, q):
            return None

    class FakeDb:
        locks = Locks()

    monkeypatch.setattr(booking_lock, "db", FakeDb())
    monkeypatch.setattr(booking_lock, "LEASE_S", 0.2)
    monkeypatch.setattr(booking_lock, "RENEWALS", {"count": 0, "last": None})

    async def slow():
        async with booking_lock.booking_lock("b-3ir"):
            await asyncio.sleep(0.35)  # > half the lease, < a full lease

    _run(slow())
    assert Locks.renewed >= 2 and booking_lock.RENEWALS["count"] >= 2


def test_redundant_prefix_indexes_are_not_in_the_index_set():  # REQ-433
    import json

    import db as dbm

    snap = json.load(open(os.path.join(os.path.dirname(__file__), "..", "docs", "index_snapshot.json")))
    for coll, name in dbm.REDUNDANT_INDEXES:
        assert f"{coll}.{name}" not in snap, name


def test_hold_without_expiry_is_refused_by_the_database(admin_headers):  # REQ-434
    from pymongo import MongoClient
    from pymongo.errors import WriteError

    cli = MongoClient(os.environ["MONGO_URL"])
    d = cli[os.environ.get("KKT_TEST_DB", "kkt_test")]
    f = d.flats.find_one({"status": "Available"}, {"_id": 0, "id": 1})
    with pytest.raises(WriteError):
        d.flats.update_one({"id": f["id"]}, {"$set": {"status": "Hold", "hold": {"reason": "raw write, no expiry"}}})
    assert d.flats.find_one({"id": f["id"]})["status"] == "Available"


def test_demand_sequence_guard_covers_long(admin_headers):  # REQ-437
    from pymongo import MongoClient

    cli = MongoClient(os.environ["MONGO_URL"])
    d = cli[os.environ.get("KKT_TEST_DB", "kkt_test")]
    ix = next(
        v
        for v in d.demands.index_information().values()
        if [k for k, _ in v["key"]] == ["booking_id", "installment_seq"]
    )
    assert ix["partialFilterExpression"]["installment_seq"] == {"$type": ["int", "long"]}


def test_system_health_shows_the_3ir_lines(admin_headers):
    t = time.time()
    d = requests.get(f"{ROOT}/api/admin/ops", headers=admin_headers, timeout=30).json()["review_3ir"]
    assert d["transaction_mode"]["confirmed"] is True
    for k in (
        "holds_without_future_expiry",
        "cache_too_large",
        "lease_renewals",
        "zero_access_indexes",
        "offsite_backup",
    ):
        assert k in d
    assert time.time() - t < 10


def test_process_cache_records_a_result_too_large_to_keep(monkeypatch):  # REQ-432 (ttlcache drop was silent)
    from services import cache, ttlcache

    monkeypatch.setattr(cache, "TOO_LARGE", {})
    monkeypatch.setattr(ttlcache, "MAX_BYTES", 4000)
    ttlcache.put("rep:huge-report:k", ["x" * 100] * 50, ttl=5)
    assert "rep:huge-report" in cache.TOO_LARGE and ttlcache.get("rep:huge-report:k") is None


def test_as_of_share_state_counts_a_reversed_other_charge_receipt(monkeypatch):  # 3IR gate: preview tie-out
    import uuid

    from motor.motor_asyncio import AsyncIOMotorClient

    import db as dbmod
    from services import definitions as D

    bid = f"t3ir-{uuid.uuid4()}"
    z = {k: 0 for k in D._LINEAR}
    rows = [
        {
            **z,
            "seq": 1,
            "type": "OTHER_CHARGE_DEMAND",
            "udhar_paise": 500,
            "jama_paise": 0,
            "other_charges_due_paise": 500,
        },
        {
            **z,
            "seq": 2,
            "type": "OTHER_CHARGE_PAYMENT",
            "udhar_paise": 0,
            "jama_paise": 200,
            "other_charges_due_paise": 300,
        },
        {**z, "seq": 3, "type": "REVERSAL", "udhar_paise": 0, "jama_paise": -200, "other_charges_due_paise": 500},
        {**z, "seq": 4, "type": "REVERSAL", "udhar_paise": 0, "jama_paise": -100, "other_charges_due_paise": 500},
    ]

    async def go():
        d = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ.get("KKT_TEST_DB", "kkt_test")]
        monkeypatch.setattr(dbmod, "db", d)
        await d.ledger_entries.insert_many(
            [{**r, "id": f"{bid}-{r['seq']}", "amount_paise": 0, "booking_id": bid, "date": "2026-01-05"} for r in rows]
        )
        try:
            return (await D.shares_as_of([bid], __import__("datetime").date(2026, 1, 10)))[bid]
        finally:
            await d.ledger_entries.delete_many({"booking_id": bid})

    s = _run(go())
    assert s["other_charges_due_paise"] == 500 and s["outstanding_paise"] == 500 and s["advance_paise"] == 0
