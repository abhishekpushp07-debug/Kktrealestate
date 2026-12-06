"""MC4-b (REQ-1062, REQ-1063, Q-211): the Cash band of a Standard English company — that booking's cash received
against the ₹2,00,000 government limit. It warns, never blocks; KKT (KKT classic) has no band."""

from db import db
from services import wording

LIMIT_PAISE = 2_00_000 * 100
AMBER_FROM = 0.75
DEAD = ("Reversed", "Bounced", "Cancelled", "Void")
NOTE = "Cash advances of ₹20,000 or more for property are not allowed under s.185 — check with your CA."


def inr(paise: int) -> str:
    r = round(paise / 100)
    s = str(abs(r))
    head, tail = s[:-3], s[-3:]
    while len(head) > 2:
        tail, head = head[-2:] + "," + tail, head[:-2]
    return ("-" if r < 0 else "") + "₹" + (head + "," + tail if head else tail)


async def cash_paise(booking_id: str, company_id: str) -> int:
    rows = await db.payments.aggregate(
        [
            {
                "$match": {
                    "company_id": company_id,
                    "booking_id": booking_id,
                    "payment_mode_code": "CASH",
                    "status": {"$nin": list(DEAD)},
                    "is_active": {"$ne": False},
                }
            },
            {"$group": {"_id": None, "s": {"$sum": "$amount_paise"}}},
        ]
    ).to_list(1)
    return int(rows[0]["s"]) if rows else 0


def band(paise: int) -> dict:
    pct = paise / LIMIT_PAISE
    return {
        "enabled": True,
        "cash_paise": paise,
        "limit_paise": LIMIT_PAISE,
        "percent": round(pct * 100, 1),
        "tone": "red" if pct >= 1 else "amber" if pct >= AMBER_FROM else "green",
        "line": f"Cash received for this booking: {inr(paise)} of the ₹2,00,000 government limit "
        "(Income-tax Act 2025, s.186)",
        "note": NOTE,
    }


async def for_booking(booking: dict) -> dict:
    if not wording.is_standard(booking["company_id"]):
        return {"enabled": False}
    return band(await cash_paise(booking["id"], booking["company_id"]))


async def after_receipt(user: dict, booking: dict, p: dict, ip: str | None, out: dict) -> None:
    """A cash receipt is saved whatever the total; at or over the limit it gets a red notice and a history row."""
    if p.get("payment_mode_code") != "CASH" or not wording.is_standard(booking["company_id"]):
        return
    from utils import write_audit

    b = await for_booking(booking)
    out["cash_band"] = b
    if b["cash_paise"] >= LIMIT_PAISE:
        out["cash_notice"] = f"Cash for this booking is now {inr(b['cash_paise'])} — above the ₹2,00,000 limit"
        await write_audit(user, "booking.cash_limit_crossed", "booking", booking["id"],
                          after={"cash_paise": b["cash_paise"], "limit_paise": LIMIT_PAISE,
                                 "receipt_number": p.get("receipt_number"), "amount_paise": p["amount_paise"]},
                          ip=ip)  # fmt: skip
