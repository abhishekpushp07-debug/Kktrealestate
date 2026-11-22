"""D3: targeted, audited removal of ONE tester booking by explicit booking number (no pattern rule). Refuses a booking
with receipts or bills, or whose customer has another booking. The flat returns to Available with its cost intact; the
booking / customer numbers go into the skipped-numbers register. Usage: python tools/remove_booking.py BK-2627-3261"""

import asyncio
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))

from db import db  # noqa: E402
from services.hard_purge import _rebuild_reads, register_purged  # noqa: E402
from utils import now_iso, write_audit  # noqa: E402

FLAT = {"_id": 0, "flat_number": 1, "status": 1, "booking_id": 1, "price_paise": 1, "cost_summary_paise": 1, "cost": 1}


async def main(number: str) -> dict:
    b = await db.bookings.find_one({"booking_number": number}, {"_id": 0})
    if not b:
        return {"error": "not found"}
    bid, cid = b["id"], b["customer_id"]
    for coll in ("payments", "receipts", "demands"):
        if await db[coll].count_documents({"booking_id": bid}):
            return {"error": f"refused: booking has {coll}"}
    if await db.bookings.count_documents({"customer_id": cid, "id": {"$ne": bid}}):
        return {"error": "refused: customer has another booking"}
    cust = await db.customers.find_one({"id": cid}, {"_id": 0, "customer_code": 1, "full_name": 1})
    before = await db.flats.find_one({"id": b["flat_id"]}, FLAT)
    q = {"$or": [{"booking_id": bid}, {"customer_id": cid}]}
    counts = {}
    for coll in ("generated_documents", "notifications", "leads", "customer_summaries", "ledger_entries"):
        target = db.ledger_entries.raw("targeted removal of a tester booking") if coll == "ledger_entries" else db[coll]
        counts[coll] = (await target.delete_many(q)).deleted_count
    counts["bookings"] = (await db.bookings.delete_one({"id": bid})).deleted_count
    counts["customers"] = (await db.customers.delete_one({"id": cid})).deleted_count
    await db.flats.update_one(
        {"id": b["flat_id"], "booking_id": bid},
        {"$set": {"status": "Available", "booking_id": None, "status_changed_at": now_iso()}, "$inc": {"version": 1}},
    )
    await db.parking_slots.update_many(
        {"booking_id": bid},
        [{"$set": {"status": {"$cond": [{"$ifNull": ["$flat_id", False]}, "Attached", "Available"]},
                   "booking_id": None, "customer_id": None}}],
    )  # fmt: skip
    after = await db.flats.find_one({"id": b["flat_id"]}, FLAT)
    admin = await db.users.find_one({"role_name": "Super Admin"}, {"_id": 0})
    numbers = {"bookings": [number], "customers": [cust["customer_code"]] if cust else []}
    await write_audit(admin, "admin.booking_removed", "booking", bid, before={"booking": number, "flat": before},
                      after={"counts": counts, "flat": after, "customer": cust}, company_id=b["company_id"])  # fmt: skip
    skipped = await register_purged(numbers, admin, b["company_id"])
    await _rebuild_reads()
    keep = ("flat_number", "status", "booking_id", "price_paise", "cost_summary_paise")
    return {"removed": number, "counts": counts, "numbers_registered": skipped,
            "flat_before": {k: before.get(k) for k in keep}, "flat_after": {k: after.get(k) for k in keep},
            "cost_unchanged": before["cost"] == after["cost"] and before["cost_summary_paise"] == after["cost_summary_paise"]}  # fmt: skip


if __name__ == "__main__":
    print(json.dumps(asyncio.run(main(sys.argv[1])), indent=1, default=str))
