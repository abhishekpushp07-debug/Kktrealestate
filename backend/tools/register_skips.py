"""Record receipt numbers that were consumed by a refused post before the gap-free fix (services.receipt_series) in
the audited skipped-numbers register. Issued numbers are never renumbered. Idempotent (unique on number).
Usage: python -m tools.register_skips --db test_database"""

import argparse
import asyncio
import os
import sys
from datetime import UTC, datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

PREVIEW_2627 = [  # 22 Nov 2026 05:11 UTC, tools/r0_tester_seed.py: POST /api/payments → 409 from the cap guard
    ("KKT/2627/51367", "734fcd8f9c5b418c"),
    ("KKT/2627/51369", "de0692db9bfc4dc7"),
    ("KKT/2627/51370", "85df28460dfb455b"),
]
REASON = (
    "Receipt number taken before the cap check; the post was then refused (HTTP 409, BUCKET_EXCEEDS_AGREED family "
    "from the R0 tester seed's advance / P5-mode attempts). Fixed: the insert itself now takes the number."
)


async def main(dbname: str):
    os.environ["DB_NAME"] = dbname
    from db import db
    from utils import write_audit

    await db.number_skips.create_index("number", unique=True)
    admin = await db.users.find_one({"email": "admin@kkt.in"}, {"_id": 0})
    co = await db.companies.find_one({}, {"_id": 0, "id": 1})
    n = 0
    for number, rid in PREVIEW_2627:
        if await db.number_skips.find_one({"number": number}):
            continue
        row = {
            "number": number,
            "series": "receipt",
            "fy": "2627",
            "seq": int(number.rsplit("/", 1)[1]),
            "reason": REASON,
            "source_call": f"POST /api/payments request_id={rid}",
            "consumed_at": "2026-11-22T05:11:47+00:00",
            "recorded_at": datetime.now(UTC).isoformat(),
            "company_id": co["id"],
        }
        await db.number_skips.insert_one(dict(row))
        await write_audit(admin, "numbering.skip_registered", "number_skip", number, after=row, company_id=co["id"])
        n += 1
    print(f"registered {n} skipped number(s) in {dbname}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    asyncio.run(main(ap.parse_args().db))
