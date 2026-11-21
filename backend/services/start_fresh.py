"""Phase 3J-D REQ-418 — "Start fresh — remove all bookings": every booking and every record hanging off it.

Keeps projects, towers, flats (back to Available), parking (slots stay attached to their flat), customers, leads,
visits, masters, users and the activity log. Never runs by itself: Super Admin, backup first, typed confirmation."""

from services.immutable import GuardedCollection

CONFIRM = "DELETE ALL BOOKINGS"
KEEP = frozenset(
    {"flats", "parking_slots", "leads", "customers", "audit_logs", "audit_logs_archive", "site_visits", "visits"}
)
SOLD = ("Booked", "Sold", "Registered", "Allotted")


async def _targets(dbx) -> list[str]:
    names = await dbx.list_collection_names()
    out = []
    for c in sorted(names):
        if c in KEEP or c.startswith("system.") or c == "bookings":
            continue
        if await dbx[c].find_one({"booking_id": {"$exists": True, "$ne": None}}, {"_id": 1}):
            out.append(c)
    return out


async def counts(dbx) -> dict:
    out = {"bookings": await dbx.bookings.count_documents({})}
    for c in await _targets(dbx):
        out[c] = await dbx[c].count_documents({"booking_id": {"$exists": True, "$ne": None}})
    out["flats_to_available"] = await dbx.flats.count_documents({"status": {"$in": list(SOLD)}})
    return out


def _raw(coll, reason: str):
    return coll.raw(reason) if isinstance(coll, GuardedCollection) else coll


async def purge(dbx) -> dict:
    before = await counts(dbx)
    for c in await _targets(dbx):
        await _raw(dbx[c], "start fresh: remove all bookings").delete_many(
            {"booking_id": {"$exists": True, "$ne": None}}
        )
    await dbx.bookings.delete_many({})
    await dbx.dashboard_snapshots.delete_many({})
    unlink = {"booking_id": None, "customer_id": None, "customer_name": None}
    await dbx.flats.update_many({"status": {"$in": list(SOLD)}}, {"$set": {"status": "Available", **unlink}})
    await dbx.flats.update_many({"booking_id": {"$nin": [None, ""]}}, {"$set": unlink})
    await dbx.parking_slots.update_many(
        {"status": "Allotted"}, {"$set": {"status": "Attached", "booking_id": None, "customer_id": None}}
    )
    await dbx.parking_slots.update_many({"booking_id": {"$nin": [None, ""]}}, {"$set": {"booking_id": None}})
    await dbx.leads.update_many({"booking_id": {"$nin": [None, ""]}}, {"$set": {"booking_id": None}})
    from services import counters  # banner / tower-chart unit counts follow the flats back to Available

    for b in await dbx.blocks.distinct("id"):
        await counters.recompute_block_counts(b, dbx)
    for pr in await dbx.projects.distinct("id"):
        await counters.recompute_project_counts(pr, dbx)
    return before
