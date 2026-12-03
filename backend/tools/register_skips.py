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
MEDIUM = [  # kkt_medium (scratch copy): neighbours on both sides are tools/volume_seed.py posts (remarks "volume")
    (
        "KKT/2526/29264",
        "tools/volume_seed.py POST /api/payments between KKT/2526/29263 (09:54:45.49) and /29265 (09:54:45.63) on 21 Nov",
    ),
    (
        "KKT/2627/50370",
        "tools/volume_seed.py POST /api/payments between KKT/2627/50369 (09:54:37.29) and /50371 (09:54:37.35) on 21 Nov",
    ),
]
MEDIUM_REASON = (
    "Test-data seed (tools/volume_seed.py) post refused after the number was taken (the seed logs 'payment failed' and "
    "carries on; refusal code not kept). Pre-fix; the insert now takes the number."
)
REASON = (
    "Receipt number taken before the cap check; the post was then refused (HTTP 409, BUCKET_EXCEEDS_AGREED family "
    "from the R0 tester seed's advance / P5-mode attempts). Fixed: the insert itself now takes the number."
)


async def main(dbname: str, which: str):
    os.environ["DB_NAME"] = dbname
    from db import db
    from utils import write_audit

    await db.number_skips.create_index([("number", 1), ("company_id", 1)], unique=True, name="co_number_1")
    admin = await db.users.find_one({"email": "admin@kkt.in"}, {"_id": 0})
    co = await db.companies.find_one({}, {"_id": 0, "id": 1})
    n = 0
    rows = PREVIEW_2627 if which == "preview" else MEDIUM
    for number, rid in rows:
        if await db.number_skips.find_one({"number": number}):
            continue
        row = {
            "number": number,
            "series": "receipt",
            "fy": number.split("/")[1],
            "seq": int(number.rsplit("/", 1)[1]),
            "reason": REASON if which == "preview" else MEDIUM_REASON,
            "source_call": f"POST /api/payments request_id={rid}" if which == "preview" else rid,
            "consumed_at": "2026-11-22T05:11:47+00:00" if which == "preview" else "2026-11-21T09:54+00:00",
            "recorded_at": datetime.now(UTC).isoformat(),
            "company_id": co["id"],
        }
        await db.number_skips.insert_one(dict(row))
        await write_audit(admin, "numbering.skip_registered", "number_skip", number, after=row, company_id=co["id"])
        n += 1
    print(f"registered {n} skipped number(s) in {dbname}")


async def purged(dbname: str, numbers: list[str]):
    """Numbers of test records removed by a hard purge before the purge registered them itself."""
    os.environ["DB_NAME"] = dbname
    from db import db
    from services.hard_purge import register_purged

    admin = await db.users.find_one({"email": "admin@kkt.in"}, {"_id": 0})
    co = await db.companies.find_one({}, {"_id": 0, "id": 1})
    kinds = {"customers": [n for n in numbers if n.startswith("CUST-")],
             "bookings": [n for n in numbers if n.startswith("BK-")]}  # fmt: skip
    print(f"registered {await register_purged(kinds, admin, co['id'])} purged number(s) in {dbname}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--set", choices=["preview", "medium", "purged"], default="preview")
    ap.add_argument("--numbers", nargs="*", default=[], help="--set purged: numbers already removed by a hard purge")
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)
    asyncio.run(purged(a.db, a.numbers) if a.set == "purged" else main(a.db, a.set))
