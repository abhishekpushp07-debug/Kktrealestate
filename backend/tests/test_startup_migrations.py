"""Phase 11A §4: startup migrations/backfills are idempotent against a populated pre-Phase-7 database.
Copies the seed DB into `<DB_NAME>_migtest`, strips Phase 7+ fields/settings, runs the startup path in a subprocess with
DB_NAME pointed at the copy and asserts the defaults/backfills exist. Drops the copy afterwards."""

import asyncio
import os
import subprocess
import sys

import pytest
from dotenv import load_dotenv

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402

# xdist: copy the untouched preview snapshot (read-only), not kkt_test that the other worker is writing mid-copy
SRC = os.environ.get("KKT_PREVIEW_DB") or os.environ["DB_NAME"]
DST = f"{os.environ['DB_NAME']}_migtest"
STRIP = {
    "bookings": ["payment_plan_snapshot", "payment_plan_id", "plan_acceptance", "raised_percent"],
    "demands": ["installment_seq", "installment_name", "trigger_type", "trigger_stage_id", "percent"],
    "blocks": ["construction_stages", "construction_stage_sequence", "default_cash_percent"],
    "projects": [
        "website.site_visits",
        "website.brochure_gate_enabled",
        "construction_stage_sequence",
        "default_cash_percent",
    ],
    "customers": [
        "lifecycle_stage",
        "engagement_score",
        "segment_ids",
        "preferences",
        "consent",
        "profile_migrated",
        "occupation_id",
        "salutation_id",
    ],
    "companies": ["demand_due_days"],
    "notifications": ["withdrawn"],
}
DROP = [
    "publish_hold",
    "publish_note",
    "migrations",
    "payment_plans",
    "payment_plan_assignments",
    "construction_stages",
    "catalogue_items",
    "project_summaries",
    "block_summaries",
    "customer_summaries",
    "dashboard_snapshots",
    "communications",
    "site_visits",
    "brochure_downloads",
    "locks",
    "cache",
]
SETTINGS_DROP = [
    "sla_hours",
    "catalogues_version",
    "read_models_v1",
    "customers_profile_v1",
    "seed_phase7_done",
    "migration_phase7_done",
    "seed_phase9_done",
    "counters_v1",
    "roles_version",
]


async def _batches(cursor, n=1000):
    batch = []
    async for d in cursor.batch_size(n):
        batch.append(d)
        if len(batch) == n:
            yield batch
            batch = []
    if batch:
        yield batch


async def _prepare():
    cl = AsyncIOMotorClient(os.environ["MONGO_URL"])
    await cl.drop_database(DST)
    src, dst = cl[SRC], cl[DST]
    for name in await src.list_collection_names():
        if name in DROP:
            continue
        async for docs in _batches(src[name].find({}, {"_id": 0})):  # bounded memory (audit_logs > 500 MB)
            await dst[name].insert_many(docs)
    await dst.demands.delete_many({"trigger_type": "MANUAL"})  # a pre-phase-7 DB has no hand-raised bills (3G+)
    new = [c["id"] async for c in dst.companies.find({"created_via": "signup"}, {"id": 1})]  # nor MC2 companies
    for name in await dst.list_collection_names():
        await dst[name].delete_many({"company_id": {"$in": new}})
    await dst.companies.delete_many({"id": {"$in": new}})
    p5f = [b["id"] async for b in dst.bookings.find({"billing_rule": "p5_first"}, {"id": 1})]  # nor 3A bookings
    for coll in ("demands", "payments", "ledger_entries"):
        await dst[coll].delete_many({"booking_id": {"$in": p5f}})
    await dst.bookings.delete_many({"id": {"$in": p5f}})
    await dst.flats.update_many({"booking_id": {"$in": p5f}}, {"$set": {"status": "Available", "booking_id": None}})
    for coll, fields in STRIP.items():
        await dst[coll].update_many({}, {"$unset": {f: "" for f in fields}})
    await dst.settings.delete_many({"key": {"$in": SETTINGS_DROP}})
    await dst.site_settings.update_many({}, {"$unset": {"portal_url": ""}})
    return cl


async def _check(cl):
    d = cl[DST]
    keys = {s["key"]: s["value"] for s in await d.settings.find({}, {"_id": 0}).to_list(None)}
    for k in (
        "sla_hours",
        "catalogues_version",
        "roles_version",
        "read_models_v1",
        "customers_profile_v1",
        "counters_v1",
    ):
        assert k in keys, f"settings key {k} missing after startup"
    assert (await d.companies.find_one({}))["demand_due_days"] == 15
    assert await d.catalogue_items.count_documents({}) > 300
    assert await d.construction_stages.count_documents({}) > 0 and await d.payment_plans.count_documents({}) > 0
    assert await d.blocks.count_documents(
        {"construction_stages.0": {"$exists": True}}
    ) == await d.blocks.count_documents({})
    assert await d.projects.count_documents({"website.site_visits": {"$exists": False}}) == 0
    assert await d.customers.count_documents({"lifecycle_stage": {"$exists": False}}) == 0
    planless = await cl[
        SRC
    ].bookings.distinct(  # e.g. tester fixtures booked on a block with no plan: nothing to snapshot
        "id", {"status": "Active", "payment_plan_snapshot": None, "payment_plan_id": None}
    )
    assert (
        await d.bookings.count_documents(
            {"status": "Active", "payment_plan_snapshot": {"$exists": False}, "id": {"$nin": planless}}
        )
        == 0
    ), "active bookings must get a plan snapshot"
    assert await d.demands.count_documents({"voided": {"$ne": True}, "installment_seq": {"$exists": False}}) == 0, (
        "legacy demands must be mapped to installments"
    )
    assert await d.project_summaries.count_documents({}) == await d.projects.count_documents({})
    assert await d.customer_summaries.count_documents({}) == await d.customers.count_documents({})
    ss = await d.site_settings.find_one({})
    assert "portal_url" in ss  # created (env value or None → same-origin /portal)
    assert await d.projects.count_documents({"default_cash_percent": {"$exists": False}}) == 0
    assert await d.blocks.count_documents({"default_cash_percent": {"$exists": False}}) == 0
    assert "visit_settings" in keys and keys["visit_settings"]["slot_minutes"] == 60
    assert (
        await d.catalogue_items.count_documents({"type": "lead_source"}) > 0
        and await d.catalogue_items.count_documents({"type": "locality"}) > 0
    )


RUN = """
import asyncio, os, sys
sys.path.insert(0, %r)
from server import app, lifespan, startup_tasks, STARTUP
from db import db
async def main():
    async with lifespan(app):
        while not STARTUP.get("done"):  # let the boot-time run finish first; racing it for the startup lease made the explicit pass skip migrations
            await asyncio.sleep(0.2)
        await db.locks.delete_many({"name": "startup"})
        await startup_tasks()
asyncio.run(main())
"""


def _run_startup():
    env = {**os.environ, "DB_NAME": DST, "KKT_FORCE_STARTUP": "1"}
    r = subprocess.run(
        [sys.executable, "-c", RUN % os.path.join(os.path.dirname(__file__), "..")],
        env=env,
        cwd=os.path.join(os.path.dirname(__file__), ".."),
        capture_output=True,
        text=True,
        timeout=240,
    )
    assert r.returncode == 0, r.stderr[-3000:]
    return r.stderr


@pytest.mark.load_sensitive  # copies the whole DB and asserts integrity ok: needs no in-flight writes from the other worker
@pytest.mark.load_sensitive  # whole-DB copy: no other worker may write mid-copy
def test_startup_idempotent_on_pre_phase7_db():
    loop = asyncio.new_event_loop()
    cl = loop.run_until_complete(_prepare())
    try:
        log1 = _run_startup()
        assert "integrity: ok=True" in log1, log1[-20000:]
        try:
            loop.run_until_complete(_check(cl))
        except AssertionError:
            print("STARTUP LOG TAIL:", log1[-20000:])
            raise
        before = {
            n: loop.run_until_complete(cl[DST][n].count_documents({}))
            for n in ("catalogue_items", "demands", "payment_plans", "construction_stages", "project_summaries")
        }
        _run_startup()  # second boot: no duplicates, no re-seeding
        after = {n: loop.run_until_complete(cl[DST][n].count_documents({})) for n in before}
        assert before == after, (before, after)
    finally:
        loop.run_until_complete(cl.drop_database(DST))
