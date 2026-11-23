"""3P Q-96: checksum of existing bookings/demands/receipts/ledgers/plans used by bookings (test records excluded)."""

import hashlib
import json
import os
import sys

from pymongo import MongoClient

db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
SKIP = {"_id", "updated_at", "last_seen_at", "version"}


def _h(docs):
    m = hashlib.sha256()
    for d in sorted(docs, key=lambda x: str(x.get("id"))):
        m.update(json.dumps({k: v for k, v in d.items() if k not in SKIP}, sort_keys=True, default=str).encode())
    return m.hexdigest()[:16], len(docs)


bookings = [b for b in db.bookings.find() if "tscheck" not in json.dumps(b, default=str)]
bids = {b["id"] for b in bookings}
plan_ids = {b.get("payment_plan_id") for b in bookings} - {None}
out = {
    "bookings": _h(bookings),
    "demands": _h([d for d in db.demands.find({"booking_id": {"$in": list(bids)}})]),
    "receipts": _h([r for r in db.receipts.find({"booking_id": {"$in": list(bids)}})]),
    "ledger_entries": _h([x for x in db.ledger_entries.find({"booking_id": {"$in": list(bids)}})]),
    "payment_plans_used": _h([p for p in db.payment_plans.find({"id": {"$in": list(plan_ids)}})]),
}
print(json.dumps(out))
if len(sys.argv) > 1:
    before = json.load(open(sys.argv[1]))
    diff = [k for k in out if list(out[k]) != list(before[k])]
    print("IDENTICAL" if not diff else f"CHANGED: {diff}")
