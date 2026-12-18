"""Phase 7 integrity check: installment demands vs. plan triggers (stage state / time) per booking, plus repair."""

import asyncio
import logging
from datetime import date

from db import db
from services import clock
from services.dues_engine import raise_due_installments, trigger_date
from services.ledger import rebuild
from utils import now_iso

logger = logging.getLogger("kkt.integrity")


async def backfill_demand_installments() -> int:
    """Map legacy / unmapped demands to their plan installment by name (fallback: milestone seq). Idempotent; safe every startup."""
    n = 0
    async for bk in db.bookings.find(
        {"payment_plan_snapshot": {"$ne": None}}, {"_id": 0, "id": 1, "payment_plan_snapshot": 1}
    ).batch_size(500):
        ins_list = bk["payment_plan_snapshot"]["installments"]
        by_name = {i["name"].strip().lower(): i for i in ins_list}
        by_seq = {i["seq"]: i for i in ins_list}
        q = {
            "booking_id": bk["id"],
            "trigger_type": {"$ne": "CATCH_UP"},
            "$or": [
                {"installment_seq": {"$exists": False}},
                {"installment_seq": None},
                {"trigger_stage_id": {"$exists": False}},
                {"trigger_stage_id": None, "trigger_type": {"$in": ["ON_STAGE", "ON_POSSESSION"]}},
            ],
        }
        async for d in db.demands.find(
            q, {"_id": 0, "id": 1, "installment_seq": 1, "installment_name": 1, "milestone_seq": 1, "milestone_name": 1}
        ).batch_size(500):
            name = (d.get("installment_name") or d.get("milestone_name") or "").strip().lower()
            ins = (
                by_seq.get(d.get("installment_seq"))
                if d.get("installment_seq") is not None
                else (by_name.get(name) or by_seq.get(d.get("milestone_seq")))
            )
            if not ins or (d.get("installment_seq") is None and ins["name"].strip().lower() != name and name):
                continue
            await db.demands.update_one(
                {"id": d["id"]},
                {
                    "$set": {
                        "installment_seq": ins["seq"],
                        "installment_name": ins["name"],
                        "trigger_type": ins["trigger_type"],
                        "trigger_stage_id": ins.get("trigger_stage_id"),
                        "percent": ins["percent"],
                    }
                },
            )
            n += 1
    if n:
        logger.info("[phase7] backfilled %s demand(s) with installment mapping", n)
    return n


async def _plan_findings(bk: dict, today: date) -> list[dict]:
    findings: list[dict] = []
    block = await db.blocks.find_one({"id": bk["block_id"]}, {"_id": 0, "construction_stages": 1}) or {}
    demands = await db.demands.find({"booking_id": bk["id"], "voided": {"$ne": True}}, {"_id": 0}).to_list(None)
    absorbed = {s for d in demands for s in d.get("absorbed_installment_seqs") or []}
    catch_up = [d for d in demands if d.get("trigger_type") == "CATCH_UP"]
    absorbed |= {d.get("installment_seq") for d in catch_up}
    by_seq: dict = {}
    for d in demands:
        if d.get("trigger_type") == "CATCH_UP":
            continue
        if d.get("installment_seq") is None:
            findings.append(_f(bk, "unmapped_demand", d, "Demand has no installment mapping"))
            continue
        by_seq.setdefault(d["installment_seq"], []).append(d)
    for ins in sorted(bk["payment_plan_snapshot"]["installments"], key=lambda x: x["seq"]):
        td = trigger_date(ins, bk, block)
        satisfied = bool(td and td <= today)
        ds = by_seq.get(ins["seq"], [])
        if len(ds) > 1:
            for d in sorted(ds, key=lambda x: x.get("created_at") or "")[1:]:
                findings.append(
                    _f(bk, "duplicate_demand", d, f"Installment {ins['seq']} '{ins['name']}' raised {len(ds)} times")
                )
        if (
            ds and not satisfied and ins["seq"] not in absorbed and not ds[0].get("rebound_at")
        ):  # re-bound after a transfer: raised legitimately in the old tower
            findings.append(
                _f(
                    bk,
                    "unsatisfied_trigger",
                    ds[0],
                    f"'{ins['name']}' raised but trigger not met ({ins['trigger_type']})",
                )
            )
        marked = {m["installment_seq"] for m in bk.get("stage_markers") or []}  # 3A: reached, nothing to bill
        if not ds and satisfied and ins["seq"] not in absorbed and ins["seq"] not in marked:
            findings.append(
                {
                    "booking_id": bk["id"],
                    "booking_number": bk["booking_number"],
                    "kind": "missing_demand",
                    "installment_seq": ins["seq"],
                    "installment_name": ins["name"],
                    "detail": f"'{ins['name']}' triggered on {td.isoformat()} but not raised",
                    "demand_number": None,
                    "paid_paise": 0,
                }
            )
    # PRE-01 (owner A): a manual bill is part of the order raised, like a plan bill
    raised_sum = sum(d["total_demand_paise"] for d in demands)
    sm = bk.get("summary") or {}
    paid_sum = sum(d["total_demand_paise"] for d in demands if d["status"] == "Paid")
    if sm.get("total_order_raised_paise", 0) != raised_sum and not (
        bk.get("transfers")
        and raised_sum > sm.get("total_order_raised_paise", 0)
        and paid_sum >= sm.get("total_order_raised_paise", 0)
    ):
        # transferred to a cheaper unit: installments already PAID at the old price exceed cum% × new agreement — the
        # excess is an advance, not a mismatch
        findings.append(
            {
                "booking_id": bk["id"],
                "booking_number": bk["booking_number"],
                "kind": "summary_mismatch",
                "installment_seq": None,
                "installment_name": None,
                "demand_number": None,
                "paid_paise": 0,
                "detail": f"summary raised {sm.get('total_order_raised_paise', 0)} ≠ demands {raised_sum}",
            }
        )
    return findings


async def integrity_report(today: date | None = None) -> dict:
    today = today or clock.today()
    findings, bookings_checked = [], 0
    async for bk in db.bookings.find(
        {"status": "Active", "payment_plan_snapshot": {"$ne": None}}, {"_id": 0}
    ).batch_size(500):
        bookings_checked += 1
        found = await _plan_findings(bk, today)
        # read-skew guard: a stage completion / payment in flight (demands written, summary not yet) is not a finding
        # — re-check once on a fresh doc
        for wait in (0.2, 0.5, 1.0, 2.0):  # the ledger rebuild drains after commit; give it up to ~4 s to land
            if not found:
                break
            await asyncio.sleep(wait)
            fresh = await db.bookings.find_one(
                {"id": bk["id"], "status": "Active", "payment_plan_snapshot": {"$ne": None}}, {"_id": 0}
            )
            found = await _plan_findings(fresh, today) if fresh else []
        findings += found
    findings += await referential_findings()
    counts: dict = {}
    for f in findings:
        counts[f["kind"]] = counts.get(f["kind"], 0) + 1
    return {
        "ok": not findings,
        "as_of": today.isoformat(),
        "ran_at": now_iso(),
        "bookings_checked": bookings_checked,
        "counts": counts,
        "findings": findings,
    }


def _f(bk: dict, kind: str, d: dict, detail: str) -> dict:
    return {
        "booking_id": bk["id"],
        "booking_number": bk["booking_number"],
        "kind": kind,
        "installment_seq": d.get("installment_seq"),
        "installment_name": d.get("installment_name") or d.get("milestone_name"),
        "demand_number": d.get("demand_number"),
        "demand_id": d["id"],
        "paid_paise": d.get("paid_paise", 0),
        "detail": detail,
    }


async def repair(actor: dict | None = None) -> dict:
    """Void unsatisfied/duplicate demands that have no payment applied, raise missing ones, rebuild ledgers. Returns before/after reports."""
    before = await integrity_report()
    ts, voided, skipped, touched = now_iso(), [], [], set()
    for f in before["findings"]:
        if f["kind"] == "open_demand_on_inactive_booking":  # close it the way cancellation would have
            await db.demands.update_one(
                {"id": f["demand_id"]},
                {"$set": {"status": "Cancelled", "cancelled_at": ts, "closed_by": "integrity_repair"}},
            )
            voided.append(f["demand_number"])
            touched.add(f["booking_id"])
            continue
        if f["kind"] in ("unsatisfied_trigger", "duplicate_demand"):
            d = await db.demands.find_one({"id": f["demand_id"]}, {"_id": 0, "demand_date": 1, "booking_id": 1})
            # same rule as stage undo: a payment dated on/after the demand blocks; earlier advances auto-applied FIFO do not
            if (
                f["paid_paise"] > 0
                and d
                and await db.payments.count_documents(
                    {
                        "booking_id": d["booking_id"],
                        "status": {"$nin": ["Reversed", "Bounced", "Cancelled"]},
                        "payment_date": {"$gte": d["demand_date"]},
                    }
                )
            ):
                skipped.append({**f, "reason": "payment received after demand"})
                continue
            await db.demands.update_one(
                {"id": f["demand_id"], "voided": {"$ne": True}},
                {
                    "$set": {
                        "voided": True,
                        "voided_at": ts,
                        "voided_by": (actor or {}).get("id", "system"),
                        "status": "Voided",
                        "void_reason": f"Integrity repair: {f['detail']}",
                    }
                },
            )
            voided.append(f["demand_number"])
            from services.portal_notify import retract_for_demands

            await retract_for_demands([{"id": f["demand_id"], "demand_number": f["demand_number"]}])
        touched.add(f["booking_id"])
    raised = 0
    for bid in touched:
        bk = await db.bookings.find_one({"id": bid}, {"_id": 0})
        if bk:
            raised += len(await raise_due_installments(bk, posted_at=ts, actor=actor))
            await rebuild(bid)
    after = await integrity_report()
    return {
        "voided": voided,
        "raised": raised,
        "skipped": skipped,
        "before": before["counts"],
        "after": after["counts"],
        "ok": after["ok"],
    }


def _rf(kind: str, detail: str, **ids) -> dict:
    return {
        "kind": kind,
        "detail": detail,
        "booking_id": ids.get("booking_id"),
        "booking_number": ids.get("booking_number"),
        "installment_seq": None,
        "installment_name": None,
        "demand_number": None,
        "paid_paise": 0,
        **{k: v for k, v in ids.items() if k not in ("booking_id", "booking_number")},
    }


async def open_demand_on_inactive_booking_findings() -> list[dict]:
    """Law: cancellation closes every open demand. An Open/Partially Paid demand on a non-live booking is a finding (nightly + ?fresh=1)."""
    from services.definitions import LIVE_BOOKING_STATUSES, OPEN_DEMAND_STATUSES

    out = []
    rows = await db.demands.aggregate(
        [
            {"$match": {"voided": {"$ne": True}, "status": {"$in": OPEN_DEMAND_STATUSES}}},
            {
                "$lookup": {
                    "from": "bookings",
                    "localField": "booking_id",
                    "foreignField": "id",
                    "as": "b",
                    "pipeline": [{"$project": {"_id": 0, "status": 1, "booking_number": 1}}],
                }
            },
            {"$unwind": "$b"},
            {"$match": {"b.status": {"$nin": LIVE_BOOKING_STATUSES}}},
            {
                "$project": {
                    "_id": 0,
                    "id": 1,
                    "demand_number": 1,
                    "booking_id": 1,
                    "status": 1,
                    "paid_paise": 1,
                    "b": 1,
                }
            },
        ]
    ).to_list(None)
    for r in rows:
        out.append(
            {
                **_rf(
                    "open_demand_on_inactive_booking",
                    f"{r['demand_number']} is {r['status']} but booking {r['b']['booking_number']} is {r['b']['status']}",
                    booking_id=r["booking_id"],
                    booking_number=r["b"]["booking_number"],
                ),
                "demand_id": r["id"],
                "demand_number": r["demand_number"],
                "paid_paise": r.get("paid_paise") or 0,
            }
        )
    return out


def _status_findings(live_by_flat: dict, flat_status: dict, flat_number: dict, out: list) -> None:
    """Flat status vs live bookings (double booking, Booked/Sold without a live booking and vice versa)."""
    for fid, bks in live_by_flat.items():
        if len(bks) > 1:
            out.append(
                _rf("double_booked_flat", f"flat {flat_number.get(fid, fid)} has {len(bks)} live bookings", flat_id=fid)
            )
        st = flat_status.get(fid)
        if st and st not in ("Booked", "Sold"):
            out.append(
                _rf(
                    "flat_status_mismatch",
                    f"flat {flat_number.get(fid, fid)} is {st} but has a live booking",
                    flat_id=fid,
                    booking_id=bks[0][0],
                    booking_number=bks[0][1],
                )
            )
    for fid, st in flat_status.items():
        if st in ("Booked", "Sold") and fid not in live_by_flat:
            out.append(
                _rf(
                    "flat_status_mismatch",
                    f"flat {flat_number.get(fid, fid)} is {st} without a live booking",
                    flat_id=fid,
                )
            )


async def _orphan_and_counter_findings(booking_ids: set, out: list) -> None:
    """Payments/demands pointing at missing bookings; numbering counters behind the max issued number."""
    # orphans: stream distinct booking_ids of payments/demands instead of $nin over the full id list
    for coll, kind, field in (
        ("payments", "orphan_payment", "receipt_number"),
        ("demands", "orphan_demand", "demand_number"),
    ):
        async for row in db[coll].aggregate(
            [{"$group": {"_id": "$booking_id", "ref": {"$first": f"${field}"}, "doc": {"$first": "$id"}}}],
            allowDiskUse=True,
        ):
            # booking create writes its bills before the booking row: re-read so an in-flight create is not an orphan
            if row["_id"] not in booking_ids and not await db.bookings.find_one({"id": row["_id"]}, {"_id": 1}):
                out.append(_rf(kind, f"{coll[:-1]} {row['ref']} → missing booking", **{f"{coll[:-1]}_id": row["doc"]}))
    # counters vs max numbers (numbering scope "<kind>_number", key = FY)
    for coll, field, kind in (
        ("bookings", "booking_number", "booking"),
        ("demands", "demand_number", "demand"),
        ("payments", "receipt_number", "receipt"),
    ):
        async for row in db[coll].aggregate(
            [
                {"$match": {field: {"$type": "string"}}},
                {
                    "$group": {
                        "_id": {"$arrayElemAt": [{"$split": [f"${field}", "-" if coll != "payments" else "/"]}, 1]},
                        "mx": {
                            "$max": {
                                "$toInt": {
                                    "$arrayElemAt": [{"$split": [f"${field}", "-" if coll != "payments" else "/"]}, -1]
                                }
                            }
                        },
                    }
                },
            ]
        ):
            ctr = await db.counters.find_one({"scope": f"{kind}_number", "key": row["_id"]}, {"_id": 0, "seq": 1})
            if ctr is not None and row["mx"] > int(ctr.get("seq") or 0):
                out.append(
                    _rf(
                        "counter_behind",
                        f"{field} max {row['mx']} in FY {row['_id']} > counter {ctr.get('seq')}",
                        counter=f"{kind}_number/{row['_id']}",
                    )
                )


async def referential_findings() -> list[dict]:
    """Orphans, flat↔booking status consistency, per-booking ledger invariants, bucket caps and counters vs max numbers.
    Phase J.2: streams every large collection (projections + async for); memory is O(ids), never O(documents)."""
    out: list[dict] = await open_demand_on_inactive_booking_findings()
    projects = {p["id"] for p in await db.projects.find({}, {"_id": 0, "id": 1}).to_list(None)}
    blocks = {b["id"]: b["project_id"] async for b in db.blocks.find({}, {"_id": 0, "id": 1, "project_id": 1})}
    for bid, pid in blocks.items():
        if pid not in projects:
            out.append(_rf("orphan_block", f"block {bid} → missing project {pid}", block_id=bid))
    flat_status: dict[str, str] = {}
    flat_number: dict[str, str] = {}
    async for f in db.flats.find({}, {"_id": 0, "id": 1, "block_id": 1, "status": 1, "flat_number": 1}).batch_size(500):
        flat_status[f["id"]] = f["status"]
        if f["status"] in ("Booked", "Sold") or f["block_id"] not in blocks:
            flat_number[f["id"]] = f["flat_number"]
        if f["block_id"] not in blocks:
            out.append(_rf("orphan_flat", f"flat {f['flat_number']} → missing block {f['block_id']}", flat_id=f["id"]))
    customers = {c["id"] async for c in db.customers.find({}, {"_id": 0, "id": 1})}
    live_by_flat: dict[str, list] = {}
    booking_ids: set[str] = set()
    proj = {
        "_id": 0,
        "id": 1,
        "booking_number": 1,
        "flat_id": 1,
        "customer_id": 1,
        "status": 1,
        "summary": 1,
        "cash_agreed_paise": 1,
        "account_agreed_paise": 1,
    }
    async for bk in db.bookings.find({}, proj).batch_size(500):
        booking_ids.add(bk["id"])
        if (
            bk["flat_id"] not in flat_status and bk["status"] != "Cancelled"
        ):  # a cancelled booking may outlive a flat removed later (test blocks, re-planned towers)
            out.append(
                _rf(
                    "orphan_booking_flat",
                    f"booking → missing flat {bk['flat_id']}",
                    booking_id=bk["id"],
                    booking_number=bk["booking_number"],
                )
            )
        if bk["customer_id"] not in customers:
            out.append(
                _rf(
                    "orphan_booking_customer",
                    f"booking → missing customer {bk['customer_id']}",
                    booking_id=bk["id"],
                    booking_number=bk["booking_number"],
                )
            )
        if bk["status"] in ("Active", "Completed"):
            live_by_flat.setdefault(bk["flat_id"], []).append((bk["id"], bk["booking_number"]))
        if bk["status"] == "Active":
            tmp: list = []
            await _booking_ledger_findings(bk, tmp)
            if tmp:  # read-skew guard: a payment in flight (ledger/payment written, summary not yet) is not a finding — re-check once on a fresh doc
                await asyncio.sleep(0.2)
                fresh = await db.bookings.find_one({"id": bk["id"]}, proj)
                tmp = []
                if fresh:
                    await _booking_ledger_findings(fresh, tmp)
            out.extend(tmp)
    del customers
    _status_findings(live_by_flat, flat_status, flat_number, out)
    del flat_status, flat_number
    await _orphan_and_counter_findings(booking_ids, out)
    return out


async def _booking_ledger_findings(bk: dict, out: list) -> None:
    """Cleared flat-value payments vs summary, caps, dues = raised − paid — one aggregation per booking, no payment list."""
    sm = bk.get("summary") or {}
    from services.allocation import explode  # S3.1: split receipts count per allocation, not per document

    agg: dict = {}
    async for p0 in db.payments.find(
        {"booking_id": bk["id"], "status": "Cleared"},
        {"_id": 0, "against": 1, "payment_category": 1, "amount_paise": 1, "allocations": 1, "other_charge_line_id": 1},
    ):
        for p in explode(p0):
            if p["against"] == "FLAT_VALUE":
                agg[p["payment_category"]] = agg.get(p["payment_category"], 0) + p["amount_paise"]
    cash_paid, acc_paid = agg.get("Cash", 0), agg.get("Account", 0)
    if (
        sm
    ):  # REQ-249: an approved waiver settles the share like a receipt (Jama credit), so the summary counts it as paid
        cash_paid += sm.get("cash_waived_paise", 0)
        acc_paid += sm.get("account_waived_paise", 0)
    from services.ledger import share_cap  # REQ-343: a share's cap grows by the manual bills raised on it

    if cash_paid > await share_cap(bk, "Cash") or acc_paid > await share_cap(bk, "Account"):
        out.append(
            _rf(
                "bucket_cap_exceeded",
                f"cash {cash_paid}/{bk['cash_agreed_paise']} account {acc_paid}/{bk['account_agreed_paise']}",
                booking_id=bk["id"],
                booking_number=bk["booking_number"],
            )
        )
    if sm and (sm.get("cash_paid_paise", cash_paid) != cash_paid or sm.get("account_paid_paise", acc_paid) != acc_paid):
        out.append(
            _rf(
                "summary_paid_mismatch",
                f"summary cash {sm.get('cash_paid_paise')}≠{cash_paid} / account {sm.get('account_paid_paise')}≠{acc_paid}",
                booking_id=bk["id"],
                booking_number=bk["booking_number"],
            )
        )
    last = await db.ledger_entries.find_one(
        {"booking_id": bk["id"]}, {"_id": 0, "outstanding_paise": 1}, sort=[("seq", -1)]
    )
    if (
        last
        and sm
        and last.get("outstanding_paise") is not None
        and sm.get("due_paise") is not None
        and last["outstanding_paise"] != sm["due_paise"]
    ):
        # read skew guard: a payment in flight (ledger appended, summary not yet written) is not a finding — re-read once before reporting
        await asyncio.sleep(0.2)
        fresh = await db.bookings.find_one({"id": bk["id"]}, {"_id": 0, "summary.due_paise": 1}) or {}
        last = await db.ledger_entries.find_one(
            {"booking_id": bk["id"]}, {"_id": 0, "outstanding_paise": 1}, sort=[("seq", -1)]
        )
        due = (fresh.get("summary") or {}).get("due_paise")
        if last and due is not None and last.get("outstanding_paise") != due:
            out.append(
                _rf(
                    "ledger_due_mismatch",
                    f"last ledger outstanding {last['outstanding_paise']} ≠ summary due {due}",
                    booking_id=bk["id"],
                    booking_number=bk["booking_number"],
                )
            )
