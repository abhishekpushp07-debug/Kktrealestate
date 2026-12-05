"""3J (root): re-point P5-mode receipts that an older allocator applied to Account / GST lines onto the P5 share
(open P5 bills first, any excess = P5 advance), then rebuild the booking. Dry run unless --apply. Idempotent.
Usage: DB_NAME=<db> python tools/repair_p5_receipts.py [--apply]"""

import argparse
import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db import db  # noqa: E402

LIVE = {"$nin": ["Reversed", "Bounced", "Cancelled"]}
CROSSED = {
    "payment_mode_code": "CASH",
    "status": LIVE,
    "$or": [
        {"against": "OTHER_CHARGE"},
        {"payment_category": "Account"},
        {"allocations.kind": "OTHER_CHARGE"},
        {"allocations.category": "Account"},
    ],
}


async def main(apply: bool) -> int:
    from services.ledger import rebuild
    from utils import write_audit

    rows = await db.payments.find(CROSSED, {"_id": 0}).to_list(None)
    print(f"{os.environ['DB_NAME']}: {len(rows)} P5-mode receipt(s) touching Account / GST")
    for p in rows:
        new = [{"kind": "FLAT_VALUE", "category": "Cash", "name": "P5 share", "amount_paise": p["amount_paise"]}]
        print(
            f"  {p['receipt_number']} {p['booking_number']} ₹{p['amount_paise'] / 100:,.0f} was {p.get('allocations')}"
        )
        if not apply:
            continue
        await db.payments.update_one(
            {"id": p["id"]},
            {
                "$set": {
                    "against": "FLAT_VALUE",
                    "payment_category": "Cash",
                    "other_charge_line_id": None,
                    "other_charge_name": None,
                    "allocations": new,
                }
            },
        )
        await rebuild(p["booking_id"])
        await write_audit(
            {"id": "system", "name": "3J P5 repair", "company_id": p["company_id"], "role": "system"},
            "payment.reallocate",
            "payment",
            p["id"],
            before={"allocations": p.get("allocations"), "payment_category": p.get("payment_category")},
            after={"allocations": new, "payment_category": "Cash", "reason": "P5 mode settles P5 bills only"},
            ip=None,
        )
    if apply and rows:  # monthly series (Trends / Home) are a read model: refresh the months these receipts sit in
        from services import trends

        await trends.on_dirty(
            {p["project_id"] for p in rows}, {p["customer_id"] for p in rows}, {p["company_id"] for p in rows}
        )
    return len(rows)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    asyncio.run(main(ap.parse_args().apply))
