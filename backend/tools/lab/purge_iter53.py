"""A3-r1 approved one-off (preview only): remove the iteration-53 tester residue (tscheck customers) with the guarded
purge_tester path. Exact ids are asserted against the approved list before anything is written; every affected
document is exported first; audit rows are append-only (exported and kept)."""

import asyncio
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), ".env"))

from db import db
from services.counters import recompute_all
from tools import purge_tester as PT
from utils import write_audit

OUT = "/root/kkt_qa_archive/phase-a3/purge_iteration53.json"
APPROVED = {
    "customers": {f"CUST-2627-{n}" for n in range(8049, 8053)},
    "bookings": {"BK-2627-3373", "BK-2627-3374"},
    "receipts": {f"KKT/2627/{n}" for n in range(51468, 51472)},
    "documents": {"KKT/INV/2627/00048", "KKT/INV/2627/00049", "P5/2627/00054", "P5/2627/00055"},
    "flats": {"OR-902", "OR-904"},
}


async def main():
    assert os.environ["DB_NAME"] == "test_database", "preview DB only"
    plan = await PT.main(True)
    for k, v in APPROVED.items():
        assert set(plan[k]) == v, (k, plan[k])
    assert not plan["bills"] and not plan["views"] and not plan["leads"], plan
    assert not any(plan["masters"].values()), plan["masters"]
    custs = await db.customers.find({"customer_code": {"$in": sorted(APPROVED["customers"])}}, {"_id": 0}).to_list(None)
    cids = [c["id"] for c in custs]
    books = await db.bookings.find({"customer_id": {"$in": cids}}, {"_id": 0}).to_list(None)
    bids = [b["id"] for b in books]
    fids = [b["flat_id"] for b in books]
    pids = [p["id"] async for p in db.payments.find({"booking_id": {"$in": bids}}, {"id": 1})]
    q = {"$or": [{"booking_id": {"$in": bids}}, {"customer_id": {"$in": cids}}, {"payment_id": {"$in": pids}}]}
    export = {"plan": plan, "customers": custs, "bookings": books,
              "flats_now": await db.flats.find({"id": {"$in": fids}}, {"_id": 0}).to_list(None)}  # fmt: skip
    for coll in sorted(await db.list_collection_names()):
        if coll in PT.KEEP or coll.startswith("system."):
            continue
        rows = await db[coll].find(q, {"_id": 0}).to_list(None)
        if rows:
            export[coll] = rows
    export["audit_logs_kept"] = await db.audit_logs.find(
        {"entity_id": {"$in": cids + bids + fids + pids}}, {"_id": 0}
    ).to_list(None)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as fh:
        json.dump(export, fh, indent=1, default=str)
    print("exported", {k: (len(v) if isinstance(v, list) else 1) for k, v in export.items()})
    res = await PT.main(False)
    await recompute_all()
    admin = await db.users.find_one({"email": "admin@kkt.in"}, {"_id": 0})
    await write_audit(admin, "preview.purge_tester_residue", "company", admin["company_id"],
                      before={"plan": plan, "export": OUT,
                              "audit_rows_kept": [a.get("id") for a in export["audit_logs_kept"]]},
                      after={"reason": "iteration-53 independent tester residue on preview; approved purge",
                             "purge": res["counts"]}, company_id=admin["company_id"])  # fmt: skip
    flats = await db.flats.find(
        {"id": {"$in": fids}}, {"_id": 0, "flat_number": 1, "status": 1, "booking_id": 1}
    ).to_list(None)
    print(
        json.dumps(
            {"counts": res["counts"], "flats_available": res.get("flats_available"), "flats": flats}, default=str
        )
    )


asyncio.run(main())
