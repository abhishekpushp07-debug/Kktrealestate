"""REF1 (REQ-1866..1868): the one refund rule for a cancelled booking, used by every report and app screen.

A refund is a parent record (no parent_refund_id). Its split children are parts of that refund, never refunds of their
own. Paid = Σ over the Paid parents of amount_total (else amount), paid on or before `day`. Owed = payable − paid, never
below 0. Status: Paid if any parent is Paid; otherwise the latest parent by created time (ties: refund number)."""

from collections import defaultdict

from db import db


def is_part(r: dict) -> bool:
    return bool(r.get("parent_refund_id"))


def state(payable: int, refunds: list[dict], day: str | None = None) -> dict:
    parents = [r for r in refunds if not is_part(r)]
    paid_ps = [
        r for r in parents if r.get("status") == "Paid" and (day is None or (r.get("paid_date") or "9999") <= day)
    ]
    paid = sum(r.get("amount_total_paise") or r.get("amount_paise") or 0 for r in paid_ps)
    if paid_ps:
        status = "Paid"
    elif parents:
        status = max(parents, key=lambda r: (r.get("created_at") or "", r.get("refund_number") or "", r["id"]))[
            "status"
        ]
    else:
        status = "Pending" if payable else "None"
    return {"payable": payable, "paid": paid, "owed": max(payable - paid, 0), "status": status}


async def by_booking(booking_ids: list[str]) -> dict[str, list[dict]]:
    out = defaultdict(list)
    async for r in db.refunds.find({"booking_id": {"$in": list(booking_ids)}}, {"_id": 0}).sort(
        [("created_at", 1), ("id", 1)]
    ):
        out[r["booking_id"]].append(r)
    return out
