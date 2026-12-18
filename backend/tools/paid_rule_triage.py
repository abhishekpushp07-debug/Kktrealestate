"""5S S4 triage: on the drill scratch DB, compare the old drill rule (Σ cleared doc-level FLAT_VALUE) and the System
Health rule (explode allocations + approved waivers) on every Active booking. Usage: DB_NAME=kkt_audit_scratch python -m tools.paid_rule_triage"""

import asyncio
import json
import os

from pymongo import MongoClient

from services.allocation import explode

db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
rows, old_bad, new_bad = [], 0, 0
for b in db.bookings.find({"status": "Active"}, {"_id": 0, "id": 1, "booking_number": 1, "summary": 1}):
    s = b.get("summary") or {}
    if s.get("paid_paise") is None:
        continue
    pays = list(db.payments.find({"booking_id": b["id"], "status": "Cleared"}, {"_id": 0}))
    if any(a.get("kind") == "OTHER_CHARGE" for p in pays for a in p.get("allocations") or []):
        continue  # the old rule skipped these too
    old = sum(p["amount_paise"] for p in pays if p.get("against") == "FLAT_VALUE")
    new = sum(x["amount_paise"] for p in pays for x in explode(p) if x["against"] == "FLAT_VALUE")
    waived = s.get("cash_waived_paise", 0) + s.get("account_waived_paise", 0)
    w_docs = list(
        db.waivers.find({"booking_id": b["id"], "status": "Approved"}, {"_id": 0, "amount_paise": 1, "reason": 1})
    )
    if s["paid_paise"] != old:
        old_bad += 1
        rows.append({"booking": b["booking_number"], "paid": s["paid_paise"], "old_cleared": old, "diff": s["paid_paise"] - old,
                     "waived": waived, "approved_waivers": w_docs})  # fmt: skip
    new_bad += s["paid_paise"] != new + waived
from services.integrity import integrity_report  # noqa: E402

ir = asyncio.run(integrity_report())
kinds = {}
for f in ir.get("findings", []):
    kinds[f.get("kind") or f.get("code")] = kinds.get(f.get("kind") or f.get("code"), 0) + 1
print(json.dumps({"old_rule_flags": old_bad, "system_rule_flags": new_bad,
                  "flags_explained_by_waivers": sum(r["diff"] == r["waived"] for r in rows),
                  "integrity_findings": kinds, "examples": rows[:6]}, indent=1, default=str))  # fmt: skip
