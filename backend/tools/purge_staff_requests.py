"""B3-r2: archive then remove tester-left staff requests by exact id (tscheck names only; audit rows kept).
Usage: python tools/purge_staff_requests.py --ids ID,ID [--dry-run]"""

import asyncio
import gzip
import json
import os
import sys
from datetime import UTC, datetime

from db import db
from utils import write_audit


async def main(ids: list[str], dry: bool) -> dict:
    rows = await db.staff_requests.find({"id": {"$in": ids}}, {"_id": 0}).to_list(None)
    bad = sorted(set(ids) - {r["id"] for r in rows if r["name"].startswith("tscheck")})
    if bad:
        raise SystemExit(f"refused: not tscheck staff requests: {bad}")
    plan = {"requests": [(r["id"], r["name"], r["status"], r["created_at"]) for r in rows]}
    if dry:
        return plan
    path = f"/root/kkt_db_backups/staff_request_purge_{datetime.now(UTC):%Y%m%dT%H%M%SZ}.json.gz"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with gzip.open(path, "wt") as f:
        json.dump(rows, f, default=str)
    n = (await db.staff_requests.delete_many({"id": {"$in": ids}})).deleted_count
    admin = await db.users.find_one({"email": "admin@kkt.in"}, {"_id": 0})
    await write_audit(admin, "admin.tester_residue_purged", "system", "staff_requests",
                      after={"staff_requests": n, "ids": ids, "archive": path})  # fmt: skip
    return plan | {"deleted": n, "archive": path}


if __name__ == "__main__":
    ids = sys.argv[sys.argv.index("--ids") + 1].split(",")
    print(json.dumps(asyncio.run(main(ids, "--dry-run" in sys.argv)), indent=1, default=str))
