# CM deterministic repro (untracked, lab copy only): a KKT write's read-model mark consumed by the per-company sweep's
# flush in ANOTHER company's context -> KKT summaries/dashboard never refreshed. Control: the same flush in KKT context.
import asyncio
import json
import sys

from core import company_scope as cs
from db import db
from services import read_model_state as st
from services import read_models as rm

KKT = "182de9cf-682c-4b2b-9ded-57c88e7d418f"
OTHER = "fe19dbe9-c11b-4e58-bf72-9d70ed034f85"  # tscheck Alpha Builders, the next company in the sweep order


async def trial(flush_company: str) -> dict:
    with cs.use_company(KKT, "repro"):
        flat = await db.flats.find_one({"company_id": KKT, "status": "Available", "is_active": True}, {"_id": 0})
        pid, bid = flat["project_id"], flat["block_id"]
        await rm.refresh_block(bid)
        await rm.refresh_project(pid)
        await rm.compute_dashboard(KKT, None)
        before = (await rm.get_dashboard(KKT, None))["payload"]["totals"]["available"]
        await db.flats.update_one({"id": flat["id"]}, {"$set": {"status": "Blocked"}})  # the business write
        await st.persist(project_id=pid, block_id=bid)  # exactly what read_models._on_change does for it
        rm.mark_dirty(project_id=pid, block_id=bid)
    with cs.use_company(flush_company, "job:read_model_sweep"):
        await rm.flush()  # the sweep's per-company flush (each_company → _sweep_once → flush)
    await asyncio.sleep(3.0)  # the debounced task (2 s) also runs; it finds nothing left to flush
    with cs.use_company(KKT, "repro"):
        truth = (await rm._units({"block_id": bid}))["available"]
        home = (await rm.get_dashboard(KKT, None))["payload"]["totals"]["available"]
        blk = (await db.block_summaries.find_one({"block_id": bid}, {"_id": 0, "units": 1}))["units"]["available"]
        marks = await db.read_model_marks.count_documents({"_id": {"$in": [f"p:{pid}", f"b:{bid}"]}})
        pending = await st.shared_pending()
    return {"flush_in": "OTHER" if flush_company == OTHER else "KKT", "home_before": before,             "home_after": home, "home_expected": before - 1, "block_truth_after": truth, "block_summary_after": blk,
            "marks_left": marks, "shared_pending": pending, "stale": home != before - 1 or blk != truth}


async def main():
    out = [await trial(OTHER), await trial(KKT), await trial(OTHER)]
    print(json.dumps(out, indent=1))
    json.dump(out, open(sys.argv[1], "w"), indent=1)


asyncio.run(main())
