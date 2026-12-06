"""3D2: how wide was the print issue? For every booking, compare the OLD allotment/cost-sheet schedule (built from
milestone_template_snapshot) with the ERP schedule (dues_engine.schedule = the bills raised or to be raised).
Read-only. Usage: python tools/pdf_schedule_compare.py [out.json]"""

import asyncio
import json
import sys

from db import db
from services import billing_rule as BR
from services.dues_engine import schedule
from services.money import pct_of


def legacy_rows(b: dict) -> list[dict]:
    """The pre-3D2 print logic, verbatim."""
    tmpl = b.get("milestone_template_snapshot") or []
    rule = BR.projection(b, [m["cumulative_percent"] for m in tmpl]) if BR.rule_of(b) == BR.P5_FIRST else None
    out, prev = [], 0
    for i, m in enumerate(tmpl):
        inc = m["cumulative_percent"] - prev
        prev = m["cumulative_percent"]
        out.append({"seq": m["seq"], "name": m["name"], "percent": inc,
                    "cash": rule[i][0] if rule else pct_of(b["cash_agreed_paise"], inc),
                    "account": rule[i][1] if rule else pct_of(b["account_agreed_paise"], inc)})  # fmt: skip
    return out


async def main() -> dict:
    res = []
    async for b in db.bookings.find({}, {"_id": 0}):
        blk = await db.blocks.find_one({"id": b["block_id"]}, {"_id": 0, "construction_stages": 1}) or {}
        dem = await db.demands.find({"booking_id": b["id"], "voided": False}, {"_id": 0}).to_list(None)
        erp = [{"seq": r["seq"], "name": r["name"], "percent": r["percent"], "cash": r["cash_expected_paise"],
                "account": r["account_expected_paise"]} for r in schedule(b, blk, dem)]  # fmt: skip
        old = legacy_rows(b)
        key = lambda r: (round(r["percent"], 2), r["cash"], r["account"])  # noqa: E731
        same = [key(r) for r in old] == [key(r) for r in erp]
        res.append({"booking": b["booking_number"], "status": b.get("status"), "rule": BR.rule_of(b),
                    "plan": (b.get("payment_plan_snapshot") or {}).get("name"), "old_matches_bills": same,
                    "old_percents": [round(r["percent"], 2) for r in old],
                    "erp_percents": [r["percent"] for r in erp]})  # fmt: skip
    return {"total": len(res), "differ": [r for r in res if not r["old_matches_bills"]],
            "same": [r["booking"] for r in res if r["old_matches_bills"]]}  # fmt: skip


if __name__ == "__main__":
    out = asyncio.run(main())
    if len(sys.argv) > 1:
        json.dump(out, open(sys.argv[1], "w"), indent=1, default=str)
    print(json.dumps({"total": out["total"], "differ": len(out["differ"]), "same": len(out["same"])}))
