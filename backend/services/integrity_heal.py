"""5S S4 nightly heal: a booking whose stored summary disagrees with its source (summary_paid_mismatch /
ledger_due_mismatch) gets ONLY its derived summary rewritten from source, under booking_lock, audited per booking.
Source records (receipts, bills, waivers, ledger lines) are never written: if the recomputed summary would still
disagree with them (stale ledger lines, bill statuses that would move), the booking stays flagged and nothing is written."""

from core.types import now_iso
from db import db
from services import ledger
from services.booking_lock import booking_lock
from utils import write_audit

KINDS = {"summary_paid_mismatch", "ledger_due_mismatch"}


def _diff(a: dict, b: dict) -> tuple[dict, dict]:
    keys = sorted(k for k in set(a) | set(b) if k != "last_payment_at" and a.get(k) != b.get(k))
    return {k: a.get(k) for k in keys}, {k: b.get(k) for k in keys}


async def _heal_one(bid: str) -> dict:
    from services.integrity import _booking_ledger_findings

    async with booking_lock(bid):
        bk = await db.bookings.find_one({"id": bid}, {"_id": 0, "money_snapshot": 0})
        if not bk:
            return {"booking_id": bid, "healed": False, "why": "booking not found"}
        out = {"booking_id": bid, "booking_number": bk.get("booking_number")}
        c = await ledger.compute(bid)
        new = c.get("summary") or {}
        if c.get("bill_writes"):
            return out | {"healed": False, "why": f"{len(c['bill_writes'])} bill status(es) would change"}
        last = await db.ledger_entries.find_one(
            {"booking_id": bid}, {"_id": 0, "outstanding_paise": 1}, sort=[("seq", -1)]
        )
        rows = c.get("rows") or []
        if rows and (not last or last.get("outstanding_paise") != rows[-1]["outstanding_paise"]):
            return out | {"healed": False, "why": "ledger lines disagree with source"}
        left: list = []
        await _booking_ledger_findings({**bk, "summary": new}, left)
        if left:
            return out | {"healed": False, "why": "; ".join(f["detail"] for f in left)}
        before, after = _diff(bk.get("summary") or {}, new)
        if not before:
            return out | {"healed": False, "why": "summary already matches source"}
        r = await db.bookings.update_one(
            {"id": bid, "ledger_rev": bk.get("ledger_rev")},
            {"$set": {"summary": new, "summary_healed_at": now_iso()}, "$inc": {"ledger_rev": 1}},
        )
        if not r.modified_count:
            return out | {"healed": False, "why": "booking changed during the heal"}
    from services.read_models import mark_dirty

    mark_dirty(project_id=bk.get("project_id"), block_id=bk.get("block_id"), customer_id=bk.get("customer_id"))
    await write_audit(
        None, "integrity.heal", "booking", bid, before=before, after=after, company_id=bk.get("company_id")
    )
    return out | {"healed": True, "fields": list(before)}


async def heal(report: dict) -> dict:
    ids = list(dict.fromkeys(f["booking_id"] for f in report.get("findings", []) if f.get("kind") in KINDS))
    results = [await _heal_one(b) for b in ids]
    res = {
        "at": now_iso(),
        "healed": [r for r in results if r["healed"]],
        "unhealed": [r for r in results if not r["healed"]],
    }
    await db.settings.update_one({"key": "integrity_last_heal"}, {"$set": {"value": res}}, upsert=True)
    return res


async def nightly() -> dict:
    """The nightly integrity step: report, heal the derived summaries, and save the System Health row (it was only
    written at start-up, so a live server that ran for weeks showed its start-up result)."""
    from services.integrity import integrity_report

    ir = await integrity_report()
    if any(f.get("kind") in KINDS for f in ir.get("findings", [])):
        if (await heal(ir))["healed"]:
            ir = await integrity_report()
    else:
        await db.settings.update_one(
            {"key": "integrity_last_heal"},
            {"$set": {"value": {"at": now_iso(), "healed": [], "unhealed": []}}},
            upsert=True,
        )
    await db.settings.update_one({"key": "integrity_last_report"}, {"$set": {"value": ir}}, upsert=True)
    return ir
