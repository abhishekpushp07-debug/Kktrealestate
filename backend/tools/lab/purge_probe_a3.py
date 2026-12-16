"""A3-5 approved one-off (preview only): purge the mistaken A3-0 probe booking BK-2627-3372 and its walk-in lead.
Exact ids only. Exports every affected document first, then runs the guarded purge_tester --bookings path, writes
"preview.purge_mistaken_probe", restores the flat's pre-probe status fields version-safely, and recomputes counters.
Audit rows are append-only: they are exported and kept, and the purge audit names them."""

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

NUMBER, BID, LID = "BK-2627-3372", "73d098df-161f-472f-974d-d8e5a6ea1e8b", "0173fb5f-51f1-45e0-a4d0-83baa01c9605"
FID = "01848b4d-9d14-4fc2-b789-6794f40067c8"
OUT = "/root/kkt_qa_archive/phase-a3/purge_BK-2627-3372.json"
PROBE_FROM, PROBE_TO = "2026-11-28T21:52:00", "2026-11-28T21:53:00"


async def main():
    assert os.environ["DB_NAME"] == "test_database", "preview DB only"
    b = await db.bookings.find_one({"id": BID, "booking_number": NUMBER, "lead_id": LID, "flat_id": FID}, {"_id": 0})
    assert b and b["status"] == "Cancelled", "booking not found in its expected state"
    q = {"$or": [{"booking_id": BID}, {"lead_id": LID}, {"id": LID}]}
    export = {"booking": b, "flat_now": await db.flats.find_one({"id": FID}, {"_id": 0})}
    for coll in sorted(await db.list_collection_names()):
        if coll in PT.KEEP or coll.startswith("system."):
            continue
        rows = await db[coll].find(q, {"_id": 0}).to_list(None)
        if rows:
            export[coll] = rows
    export["audit_logs_kept"] = await db.audit_logs.find(
        {"$or": [{"entity_id": {"$in": [BID, LID]}},
                 {"entity_id": FID, "created_at": {"$gte": PROBE_FROM, "$lt": PROBE_TO}}]}, {"_id": 0}).to_list(None)  # fmt: skip
    export["block_counters_before"] = await db.blocks.find_one(
        {"id": export["flat_now"]["block_id"]}, {"_id": 0, "counts": 1, "id": 1}
    )
    probe = sorted((a for a in export["audit_logs_kept"] if a["entity_id"] == FID), key=lambda a: a["created_at"])
    last = await db.audit_logs.find_one({"entity_id": FID, "action": "flat.status", "created_at": {"$lt": PROBE_FROM}},
                                        {"_id": 0, "created_at": 1, "after": 1}, sort=[("created_at", -1)])  # fmt: skip
    # pre-probe state: the status before the probe, changed at the last pre-probe status change (audit time)
    pre = {**((probe[0].get("before") or {}) if probe else {}), "status_changed_at": last["created_at"]}
    export["flat_pre_probe"] = pre
    with open(OUT, "w") as fh:
        json.dump(export, fh, indent=1, default=str)
    print("exported", {k: (len(v) if isinstance(v, list) else 1) for k, v in export.items()})
    res = await PT.main(False, [NUMBER])
    f = await db.flats.find_one({"id": FID}, {"_id": 0, "version": 1, "status": 1})
    restore = {k: pre[k] for k in ("status", "status_changed_at") if k in pre}
    if restore and f["status"] in ("Available", restore.get("status")):
        r = await db.flats.update_one({"id": FID, "version": f["version"]}, {"$set": restore, "$inc": {"version": 1}})
        assert r.modified_count == 1, "flat moved while restoring"
    await recompute_all()
    admin = await db.users.find_one({"email": "admin@kkt.in"}, {"_id": 0})
    await write_audit(admin, "preview.purge_mistaken_probe", "booking", BID,
                      before={"booking": NUMBER, "lead_id": LID, "flat_id": FID, "export": OUT,
                              "audit_rows_kept": [a.get("id") for a in export["audit_logs_kept"]]},
                      after={"reason": "A3-0 golden probe saved a booking on the preview DB by mistake; approved purge",
                             "purge": res["counts"], "flat_restored": restore}, company_id=admin["company_id"])  # fmt: skip
    print(json.dumps({"counts": res["counts"], "flat_restored": restore,
                      "flat_after": await db.flats.find_one({"id": FID}, {"_id": 0, "status": 1, "version": 1, "booking_id": 1})}, default=str))  # fmt: skip


asyncio.run(main())
