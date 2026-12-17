"""TRF1: a booking's flat display fields (flat_snapshot: number, type, area, floor) follow the flat it holds after a
transfer / swap; the snapshot's price fields stay as booked. TRF1R: the one-time repair of bookings moved before 12.1.2
(a start-up step under the start-up lease, watermarked per version; idempotent: a second run changes nothing)."""

import logging

from db import db

log = logging.getLogger(__name__)
FIELDS = ("flat_number", "flat_type_code", "flat_type_id", "saleable_sqft", "super_builtup_sqft", "floor")


def shown(f: dict) -> dict:
    """The display values a booking on flat f shows (as the booking create writes them)."""
    return {"flat_number": f.get("flat_number"), "flat_type_code": f.get("flat_type_code"), "flat_type_id": f.get("flat_type_id"),
            "saleable_sqft": f.get("saleable_sqft") or f.get("super_builtup_sqft"), "super_builtup_sqft": f.get("super_builtup_sqft"),
            "floor": f.get("floor")}  # fmt: skip


def flat_display(f: dict) -> dict:
    return {f"flat_snapshot.{k}": v for k, v in shown(f).items()}


def stale(snap: dict, f: dict) -> dict:
    """The $set that makes a snapshot show flat f: only the display fields it has that differ (never a price field)."""
    want = shown(f)
    return {f"flat_snapshot.{k}": want[k] for k in FIELDS if k in snap and snap[k] != want[k]}


async def repair_flat_display(dry: bool = False) -> dict:
    """TRF1R: for each booking a flat points at, set the display fields of its snapshot that differ from that flat
    (only those; the price fields and every booking no flat points at are untouched). Counts only."""
    out = {"checked": 0, "changed": 0, "fields": {}, "dry": dry}
    proj = {"_id": 0, "id": 1, "booking_id": 1, **dict.fromkeys(FIELDS, 1)}
    async for f in db.flats.find({"booking_id": {"$nin": [None, ""]}}, proj):
        b = await db.bookings.find_one({"id": f["booking_id"], "flat_id": f["id"]}, {"_id": 0, "flat_snapshot": 1})
        if not b:
            continue
        out["checked"] += 1
        diff = stale(b.get("flat_snapshot") or {}, f)
        if not diff:
            continue
        out["changed"] += 1
        for k in diff:
            out["fields"][k.split(".", 1)[1]] = out["fields"].get(k.split(".", 1)[1], 0) + 1
        if not dry:
            await db.bookings.update_one({"id": f["booking_id"], "flat_id": f["id"]}, {"$set": diff})
    log.info("[trf1r] flat display: %s", out)
    return out
