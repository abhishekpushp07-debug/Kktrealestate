"""ORD2 acceptance: full ledger rebuild on a lab copy, then a normalised dump of what the ledger / allocation own.
usage (cwd TREE/backend, MONGO_URL + DB_NAME = the lab copy): rebuild_diff.py OUT.json [--rebuild]"""

import asyncio
import hashlib
import json
import os
import sys

sys.path.insert(0, os.getcwd())
DROP = {"_id", "id", "money_rev", "ledger_rebuilt_at", "ledger_rev"}  # random row ids / rebuild stamps only


def norm(x):
    if isinstance(x, dict):
        return {k: norm(v) for k, v in sorted(x.items()) if k not in DROP and k != "rev"}
    if isinstance(x, list):
        return [norm(v) for v in x]
    return x


async def main():
    from core import company_scope as cs
    from db import db
    from services import allocation, ledger

    out_p, rb = sys.argv[1], "--rebuild" in sys.argv
    with cs.platform("ORD2 acceptance: every booking"):
        bks = await db.bookings.find({}, {"_id": 0, "id": 1, "company_id": 1}).to_list(None)
    if rb:
        for b in bks:
            with cs.use_company(b["company_id"], "ORD2 acceptance"):
                await ledger.rebuild(b["id"])
    snap = {}
    with cs.platform("ORD2 acceptance: dump"):
        snap["demands"] = {d["id"]: norm({k: d.get(k) for k in ("status", "paid_paise", "paid_parts")}) async for d in db.demands.find({}, {"_id": 0})}  # fmt: skip
        snap["bookings"] = {b["id"]: norm({k: b.get(k) for k in ("summary", "money_snapshot")}) async for b in db.bookings.find({}, {"_id": 0})}  # fmt: skip
        rows: dict = {}
        async for r in db.ledger_entries.find({}, {"_id": 0}):
            rows.setdefault(r["booking_id"], []).append(norm(r))
        snap["ledger_entries"] = {k: sorted(v, key=lambda r: r.get("seq") or 0) for k, v in rows.items()}
        snap["realign_audit"] = {a["entity_id"]: [a.get("company_id"), (a.get("after") or {}).get("booking"), len((a.get("after") or {}).get("bills") or [])] async for a in db.audit_logs.find({"action": "ledger.fifo_realign"}, {"_id": 0})}  # fmt: skip
        snap["payments_allocations"] = {p["id"]: norm(p.get("allocations")) async for p in db.payments.find({}, {"_id": 0, "id": 1, "allocations": 1})}  # fmt: skip
    plans = {}
    for b in bks:
        with cs.use_company(b["company_id"], "ORD2 acceptance"):
            full = await db.bookings.find_one({"id": b["id"]}, {"_id": 0})
            for bucket in ("Cash", "Account"):
                o = (await allocation.plan(full, 0, bucket))["open_total_paise"]
                for amt in sorted({100, o // 2, o, o + 10000}):
                    plans[f"{b['id']}|{bucket}|{amt}"] = (await allocation.plan(full, amt, bucket))["allocations"]
    snap["receipt_plans"] = plans
    json.dump(snap, open(out_p, "w"), sort_keys=True, default=str)
    print(json.dumps({k: [len(v), hashlib.sha256(json.dumps(v, sort_keys=True, default=str).encode()).hexdigest()[:12]] for k, v in snap.items()}))  # fmt: skip


asyncio.run(main())
