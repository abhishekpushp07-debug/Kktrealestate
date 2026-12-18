"""V7: audited removal of tester residue — every customer whose name starts 'tscheck', with their bookings, payments,
receipts, bills and documents, and the tester's saved report views (proj-* / tscheck-* / 'QA view …').
- Only tscheck-named customers are touched; flats return to Available with their cost unchanged (owner projects kept).
- Receipt numbers go into number_skips; invoice / P5 document numbers stay in their series marked void (the GST series
  stays consecutive, nothing is renumbered) and are registered in number_skips too, all with reason 'tester residue'.
- `--bookings BK-…,BK-…`: the same audited removal for just those bookings (customers kept; only the walk-in leads those
  bookings created go, when no other booking uses them).
- `--ids CUST-…,CUST-…`: only those tscheck customers (any id that is not a tscheck customer refuses the whole run);
  masters and saved views are kept. Every removed document is archived first (`--archive` path, gzip JSON).
Usage: python tools/purge_tester.py [--dry-run] [--bookings BK-…,BK-…] [--ids CUST-…,CUST-…]"""

import asyncio
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))

from db import db
from reports_universal import engine as E
from reports_universal import views as V
from services.counters import recompute_all
from services.hard_purge import _rebuild_reads
from utils import now_iso, write_audit

REASON = "tester residue"
NAME = {"$regex": "^tscheck"}
VIEWS = {"$regex": r"^(proj-|tscheck|QA view)"}
KEEP = {"audit_logs", "number_skips", "doc_numbers", "flats", "parking_slots", "counters", "bookings", "customers"}
COST = {"_id": 0, "flat_number": 1, "status": 1, "price_paise": 1, "cost": 1, "cost_summary_paise": 1}


async def snapshot(admin) -> dict:
    ds = await E.dataset(admin, {})
    b = V.build({}, ds, ["exec", "inventory"])
    a = b["sections"]["exec"]["lines"]["All"]
    don = {d["status"]: d["count"] for d in b["sections"]["inventory"]["donut"]}
    t = E.totals(ds["rows"])
    return {"deal": a["total_deal_value"], "agreement": t["total_agreement_value"], "p5": t["total_p5"],
            "received": a["received"], "balance_due": a["total_due"], "bookings": a["units"],
            "booked": don.get("Booked", 0) + don.get("Family", 0), "available": don.get("Available", 0)}  # fmt: skip


async def skip(number, series, admin, cid) -> int:
    if await db.number_skips.find_one({"number": number}):
        return 0
    row = {"number": number, "series": series, "reason": REASON, "recorded_at": now_iso(), "company_id": cid}
    await db.number_skips.insert_one(dict(row))
    await write_audit(admin, "numbering.skip_registered", "number_skip", number, after=row, company_id=cid)
    return 1


async def masters(dry: bool, admin, cid) -> dict:
    """3P: tester-named master records — payment plans (+ their tower attachments) and flat types, never in use by a booking."""
    plans = [p async for p in db.payment_plans.find({"name": NAME, "company_id": cid}, {"_id": 0, "id": 1, "name": 1})
             if not await db.bookings.find_one({"payment_plan_id": p["id"]})]  # fmt: skip
    blocks = [b async for b in db.blocks.find({"name": NAME, "company_id": cid}, {"_id": 0, "id": 1, "name": 1})
              if not await db.bookings.find_one({"block_id": b["id"]})]  # fmt: skip
    bids = [b["id"] for b in blocks]
    plans += [p async for p in db.payment_plans.find({"block_id": {"$in": bids}}, {"_id": 0, "id": 1, "name": 1})
              if p["id"] not in {x["id"] for x in plans}]  # fmt: skip
    fts = await db.flat_types.find({"name": NAME}, {"_id": 0, "id": 1, "name": 1}).to_list(None)
    fts = [f for f in fts if not await db.flats.find_one({"flat_type_id": f["id"], "block_id": {"$nin": bids}})]
    out = {"payment_plans": [p["name"] for p in plans], "flat_types": [f["name"] for f in fts], "towers": [b["name"] for b in blocks]}  # fmt: skip
    if dry:
        return out
    if not (plans or fts or blocks):
        out["stages"] = await stages(admin, cid)
        return out
    q = {"block_id": {"$in": bids}}
    for coll in ("flats", "construction_stage_plans", "block_summaries", "payment_plan_assignments"):
        out[f"{coll}_removed"] = (await db[coll].delete_many(q)).deleted_count
    await db.blocks.delete_many({"id": {"$in": bids}})
    pids = [p["id"] for p in plans]
    out["assignments_removed"] = (
        await db.payment_plan_assignments.delete_many({"payment_plan_id": {"$in": pids}})
    ).deleted_count
    await db.payment_plans.delete_many({"id": {"$in": pids}})
    await db.flat_types.delete_many({"id": {"$in": [f["id"] for f in fts]}})
    out["stages"] = await stages(admin, cid)
    await recompute_all()  # 3D: project/home unit counters follow the removed towers' flats
    await _rebuild_reads()
    await write_audit(admin, "admin.tester_masters_purged", "company", cid, before=out, company_id=cid)
    return out


async def stages(admin, cid) -> list[str]:
    """3P: tester-named construction stages that no tower, stage plan, template, payment plan or booking uses."""
    for coll in ("payment_plan_templates", "stage_plan_templates"):  # tester-named templates (copy sources only)
        tpl = await db[coll].find({"name": NAME}, {"_id": 0, "id": 1, "name": 1}).to_list(None)
        if tpl:
            await db[coll].delete_many({"id": {"$in": [t["id"] for t in tpl]}})
            await write_audit(admin, "admin.tester_templates_purged", "company", cid, before={coll: [t["name"] for t in tpl]}, company_id=cid)  # fmt: skip
    cand = await db.construction_stages.find({"name": NAME}, {"_id": 0, "id": 1, "name": 1}).to_list(None)
    ids = [x["id"] for x in cand]
    used = set()
    for coll, field in (
        ("construction_stage_plans", "stage_ids"),
        ("stage_plan_templates", "stage_ids"),
        ("payment_plans", "installments.trigger_stage_id"),
        ("payment_plan_templates", "installments.stage_id"),
        ("blocks", "construction_stages.stage_id"),
        ("blocks", "construction_stage_sequence.stage_id"),
        ("bookings", "payment_plan_snapshot.installments.trigger_stage_id"),
        ("demands", "trigger_stage_id"),
    ):
        used |= set(await db[coll].distinct(field, {field: {"$in": ids}}))
    gone = [x for x in cand if x["id"] not in used]
    await shells(admin, cid)
    if gone:
        await db.construction_stages.delete_many({"id": {"$in": [x["id"] for x in gone]}})
        await write_audit(admin, "admin.tester_stages_purged", "company", cid, before={"stages": [x["name"] for x in gone]}, company_id=cid)  # fmt: skip
    return [x["name"] for x in gone]


async def shells(admin, cid) -> None:
    """3D: tester-named floor templates no tower uses, and tester-named projects with no tower and no booking left."""
    fl = await db.floor_plan_templates.find({"name": NAME, "company_id": cid}, {"_id": 0, "id": 1, "name": 1}).to_list(
        None
    )
    fl = [t for t in fl if not await db.blocks.find_one({"floor_plans.floor_plan_template_id": t["id"]})]
    pr = await db.projects.find({"name": NAME, "company_id": cid}, {"_id": 0, "id": 1, "name": 1}).to_list(None)
    pr = [p for p in pr if not await db.blocks.find_one({"project_id": p["id"]})
          and not await db.bookings.find_one({"project_id": p["id"]})]  # fmt: skip
    if fl:
        await db.floor_plan_templates.delete_many({"id": {"$in": [t["id"] for t in fl]}})
    if pr:
        await db.projects.delete_many({"id": {"$in": [p["id"] for p in pr]}})
        await db.project_summaries.delete_many({"project_id": {"$in": [p["id"] for p in pr]}})
        await _rebuild_reads()  # Home totals are read models: a removed project must leave them too
    if fl or pr:
        await write_audit(admin, "admin.tester_shells_purged", "company", cid,
                          before={"floor_templates": [t["name"] for t in fl], "projects": [p["name"] for p in pr]}, company_id=cid)  # fmt: skip


async def main(dry: bool, numbers: list[str] | None = None, ids: list[str] | None = None) -> dict:
    admin = await db.users.find_one({"email": "admin@kkt.in"}, {"_id": 0})
    cid = admin["company_id"]
    if ids:
        custs = await db.customers.find({"customer_code": {"$in": ids}, "full_name": NAME, "company_id": cid},
                                        {"_id": 0}).to_list(None)  # fmt: skip
        if missing := sorted(set(ids) - {c["customer_code"] for c in custs}):
            raise SystemExit(f"refused: not tscheck customers of this company: {missing}")
        cids = [c["id"] for c in custs]
        books = await db.bookings.find({"customer_id": {"$in": cids}}, {"_id": 0}).to_list(None)
    elif numbers:
        custs, cids = [], []
        books = await db.bookings.find({"booking_number": {"$in": numbers}, "company_id": cid}, {"_id": 0}).to_list(
            None
        )
    else:
        custs = await db.customers.find({"full_name": NAME, "company_id": cid}, {"_id": 0}).to_list(None)
        cids = [c["id"] for c in custs]
        books = await db.bookings.find({"customer_id": {"$in": cids}}, {"_id": 0}).to_list(None)
    bids = [b["id"] for b in books]
    leads = [b["lead_id"] for b in books if b.get("lead_id") and numbers]
    leads = [x for x in leads if not await db.bookings.find_one({"lead_id": x, "id": {"$nin": bids}})]
    pays = await db.payments.find({"booking_id": {"$in": bids}}, {"_id": 0, "id": 1, "receipt_number": 1}).to_list(None)
    pids = [p["id"] for p in pays]
    docs = await db.doc_numbers.find({"payment_id": {"$in": pids}}, {"_id": 0}).to_list(None)
    bills = [d["demand_number"] async for d in db.demands.find({"booking_id": {"$in": bids}}, {"demand_number": 1})]
    fids = [b["flat_id"] for b in books]
    before_flats = {f["flat_number"]: f async for f in db.flats.find({"id": {"$in": fids}}, {**COST, "id": 1})}
    plan = {"customers": [c["customer_code"] for c in custs], "bookings": [b["booking_number"] for b in books],
            "receipts": [p["receipt_number"] for p in pays], "documents": [d["number"] for d in docs], "bills": bills,
            "views": 0 if (numbers or ids) else await db.report_views.count_documents({"name": VIEWS}),
            "flats": sorted(before_flats), "leads": len(leads)}  # fmt: skip
    if not (numbers or ids):
        plan["masters"] = await masters(True, admin, cid)
    if dry:
        return plan
    before = await snapshot(admin)
    q = {"$or": [{"customer_id": {"$in": cids}}, {"booking_id": {"$in": bids}}, {"payment_id": {"$in": pids}}]}
    if leads:
        q["$or"] += [{"lead_id": {"$in": leads}}, {"id": {"$in": leads}}]
    if ids:
        plan["archive"] = await archive(q, cids, bids)
    counts = {}
    for coll in sorted(await db.list_collection_names()):
        if coll in KEEP or coll.startswith("system."):
            continue
        target = db.ledger_entries.raw(f"V7 {REASON}") if coll == "ledger_entries" else db[coll]
        n = (await target.delete_many(q)).deleted_count
        if n:
            counts[coll] = n
    counts["report_views"] = (
        0 if (numbers or ids) else (await db.report_views.delete_many({"name": VIEWS})).deleted_count
    )
    counts["bookings"] = (await db.bookings.delete_many({"id": {"$in": bids}})).deleted_count
    counts["customers"] = (await db.customers.delete_many({"id": {"$in": cids}})).deleted_count
    await db.doc_numbers.update_many({"payment_id": {"$in": pids}},
                                     {"$set": {"voided": True, "void_reason": REASON, "voided_at": now_iso()}})  # fmt: skip
    await db.flats.update_many({"id": {"$in": fids}, "booking_id": {"$in": bids}},
                               {"$set": {"status": "Available", "booking_id": None, "status_changed_at": now_iso()},
                                "$inc": {"version": 1}})  # fmt: skip
    await db.parking_slots.update_many(
        {"booking_id": {"$in": bids}},
        [{"$set": {"status": {"$cond": [{"$ifNull": ["$flat_id", False]}, "Attached", "Available"]},
                   "booking_id": None, "customer_id": None}}],
    )  # fmt: skip
    n = 0
    for kind, series in (
        ("customers", "customer"),
        ("bookings", "booking"),
        ("receipts", "receipt"),
        ("bills", "demand"),
    ):
        for num in plan[kind]:
            n += await skip(num, series, admin, cid)
    for d in docs:
        n += await skip(d["number"], d["series"], admin, cid)
    after_flats = {f["flat_number"]: f async for f in db.flats.find({"id": {"$in": fids}}, COST)}
    cost_ok = all(before_flats[k]["cost"] == after_flats[k]["cost"] and before_flats[k].get("cost_summary_paise")
                  == after_flats[k].get("cost_summary_paise") for k in before_flats)  # fmt: skip
    if not (numbers or ids):  # 3D1: after the bookings/bills are gone, so towers, plans and stages go in the same run
        plan["masters"] = await masters(False, admin, cid)
    await write_audit(admin, "admin.tester_residue_purged", "company", cid, before={"plan": plan, "totals": before},
                      after={"counts": counts, "skips_registered": n}, company_id=cid)  # fmt: skip
    await recompute_all()
    await _rebuild_reads()
    after = await snapshot(admin)
    return {"plan": plan, "counts": counts, "skips_registered": n, "flats_available": all(
        f["status"] == "Available" for f in after_flats.values()), "flat_cost_unchanged": cost_ok,
        "totals_before": before, "totals_after": after}  # fmt: skip


async def archive(q: dict, cids: list[str], bids: list[str]) -> str:
    """Everything the run will delete, written to a gzip JSON before the first delete."""
    import gzip
    from datetime import UTC, datetime

    out = {}
    for coll in sorted(await db.list_collection_names()):
        if coll.startswith("system.") or coll in ("audit_logs", "audit_logs_archive"):
            continue
        qq = {"id": {"$in": cids}} if coll == "customers" else {"id": {"$in": bids}} if coll == "bookings" else q
        if coll in KEEP and coll not in ("customers", "bookings"):
            continue
        if rows := await db[coll].find(qq, {"_id": 0}).to_list(None):
            out[coll] = rows
    path = ARCHIVE or f"/root/kkt_db_backups/tester_purge_{datetime.now(UTC):%Y%m%dT%H%M%SZ}.json.gz"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with gzip.open(path, "wt") as f:
        json.dump(out, f, default=str)
    return path


def _arg(name: str) -> str | None:
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


ARCHIVE = _arg("--archive")

if __name__ == "__main__":
    nums = _arg("--bookings").split(",") if _arg("--bookings") else None
    ids = _arg("--ids").split(",") if _arg("--ids") else None
    print(json.dumps(asyncio.run(main("--dry-run" in sys.argv, nums, ids)), indent=1, default=str))
