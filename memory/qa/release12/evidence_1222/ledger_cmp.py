"""R1222 C (lab): snapshot (save) or compare the bookings + ledger rows of a lab DB, ignoring what a ledger rebuild always
renews (row ids, ledger_rebuilt_at, ledger_rev). Usage: ledger_cmp.py URL DB save FILE | compare FILE. Read-only on the DB."""

import json
import sys

from bson import json_util
from pymongo import MongoClient

url, name, op, f = sys.argv[1:5]
assert name != "test_database"
d = MongoClient(url)[name]
VOL_B = {"_id", "ledger_rebuilt_at", "ledger_rev"}
VOL_L = {"_id", "id", "created_at"}


def snap() -> dict:
    b = {x["id"]: {k: v for k, v in x.items() if k not in VOL_B} for x in d.bookings.find({})}
    rows = {}
    for r in d.ledger_entries.find({}):
        rows.setdefault(r.get("booking_id"), []).append({k: v for k, v in r.items() if k not in VOL_L})
    for k in rows:
        rows[k].sort(key=lambda r: json_util.dumps(r, sort_keys=True))
    return json.loads(json_util.dumps({"bookings": b, "rows": rows}))


if op == "save":
    json.dump(snap(), open(f, "w"))
    print("saved", f)
else:
    a, b = json.load(open(f)), snap()
    bd = [k for k in set(a["bookings"]) | set(b["bookings"]) if a["bookings"].get(k) != b["bookings"].get(k)]
    rd = [k for k in set(a["rows"]) | set(b["rows"]) if a["rows"].get(k) != b["rows"].get(k)]
    out = {"bookings": len(b["bookings"]), "bookings_changed": len(bd), "row_sets": len(b["rows"]), "row_sets_changed": len(rd)}
    for k in bd[:5]:
        x, y = a["bookings"].get(k) or {}, b["bookings"].get(k) or {}
        out.setdefault("booking_fields_changed", {})[k[:8]] = sorted(f for f in set(x) | set(y) if x.get(f) != y.get(f))
    for k in rd[:5]:
        out.setdefault("row_counts", {})[str(k)[:8]] = [len(a["rows"].get(k) or []), len(b["rows"].get(k) or [])]
    print(json.dumps(out, indent=1))
