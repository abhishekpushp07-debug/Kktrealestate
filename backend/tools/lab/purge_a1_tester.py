"""A1: audited removal of the independent tester's A1 residue (iterations 46 / 47) on real bookings — receipts whose
notes start 'tscheck' (with their ledger rows, receipt documents and generated files) and Powerful saved views named
'tscheck…'. The receipt numbers go into number_skips with reason 'tester residue'; each touched booking's ledger is rebuilt.
Usage: python tools/lab/purge_a1_tester.py [--dry-run]"""

import asyncio
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), ".env"))
from db import db
from services import ledger
from services.counters import recompute_all
from services.hard_purge import _rebuild_reads
from tools.purge_tester import REASON, skip
from utils import now_iso, write_audit

TAG = {"$regex": "^tscheck"}
PAY = {"$or": [{"notes": TAG}, {"remarks": TAG}]}


async def main(dry: bool) -> dict:
    admin = await db.users.find_one({"email": "admin@kkt.in"}, {"_id": 0})
    cid = admin["company_id"]
    pays = await db.payments.find({**PAY, "company_id": cid}, {"_id": 0}).to_list(None)
    pids = [p["id"] for p in pays]
    views = await db.powerful_views.find({"name": TAG, "company_id": cid}, {"_id": 0, "id": 1, "name": 1}).to_list(None)
    plan = {
        "receipts": [(p["receipt_number"], p["booking_number"], p["amount_paise"]) for p in pays],
        "views": [v["name"] for v in views],
    }
    if dry:
        return plan
    counts = {}
    q = {"payment_id": {"$in": pids}}
    for coll in ("documents", "generated_documents", "communications", "notifications"):
        n = (await db[coll].delete_many(q)).deleted_count
        if n:
            counts[coll] = n
    await db.doc_numbers.update_many(q, {"$set": {"voided": True, "void_reason": REASON, "voided_at": now_iso()}})
    counts["payments"] = (await db.payments.delete_many({"id": {"$in": pids}})).deleted_count
    counts["powerful_views"] = (
        await db.powerful_views.delete_many({"id": {"$in": [v["id"] for v in views]}})
    ).deleted_count
    for p in pays:
        await skip(p["receipt_number"], "receipt", admin, cid)
    for bid in {p["booking_id"] for p in pays}:  # ledger rows are derived from payments: the rebuild drops them
        await ledger.rebuild(bid)
    await recompute_all()
    await _rebuild_reads()
    await write_audit(
        admin, "admin.tester_residue_purged", "company", cid, before={"plan": plan, "counts": counts}, company_id=cid
    )
    return {"plan": plan, "counts": counts}


if __name__ == "__main__":
    print(json.dumps(asyncio.run(main("--dry-run" in sys.argv)), indent=1, default=str))
