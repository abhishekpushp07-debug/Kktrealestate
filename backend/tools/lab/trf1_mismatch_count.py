"""TRF1: COUNT bookings whose flat display fields disagree with the flat that points to them. Read-only; repairs nothing.
python -m tools.lab.trf1_mismatch_count   (uses MONGO_URL / DB_NAME of the environment it runs in)"""

import json
import os
from collections import Counter

from pymongo import MongoClient

FIELDS = ("flat_number", "flat_type_code", "flat_type_id", "saleable_sqft", "super_builtup_sqft", "floor")


def main():
    db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    proj = {"_id": 0, "id": 1, "booking_id": 1, "project_id": 1, **{k: 1 for k in FIELDS}}
    flats = {f["booking_id"]: f for f in db.flats.find({"booking_id": {"$nin": [None, ""]}}, proj)}
    out = {"db": os.environ["DB_NAME"], "flats_pointing_to_a_booking": len(flats), "bookings_checked": 0}
    stale, by_field, by_project, flat_id_wrong, transfers = 0, Counter(), Counter(), 0, Counter()
    names = {p["id"]: p.get("name") for p in db.projects.find({}, {"_id": 0, "id": 1, "name": 1})}
    for b in db.bookings.find({"id": {"$in": list(flats)}}, {"_id": 0, "id": 1, "flat_id": 1, "flat_snapshot": 1}):
        out["bookings_checked"] += 1
        f, snap = flats[b["id"]], b.get("flat_snapshot") or {}
        if b.get("flat_id") != f["id"]:
            flat_id_wrong += 1
        bad = [k for k in FIELDS if k in snap and snap.get(k) != f.get(k)]
        if bad:
            stale += 1
            by_field.update(bad)
            by_project[names.get(f.get("project_id"), f.get("project_id"))] += 1
    for t in (
        db.flat_transfers.find({}, {"_id": 0, "kind": 1}) if "flat_transfers" in db.list_collection_names() else []
    ):
        transfers[t.get("kind") or "transfer"] += 1
    out |= {
        "bookings_with_stale_flat_display": stale,
        "by_field": dict(by_field),
        "by_project": dict(by_project),
        "bookings_whose_flat_id_disagrees_with_the_flat": flat_id_wrong,
        "repaired": 0,
    }
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
