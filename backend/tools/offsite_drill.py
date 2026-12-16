"""3IR REQ-435 restore drill: fetch the latest off-cluster backup from object storage, restore it onto a scratch
database and prove the money tie-outs are identical to the source database. The scratch database is dropped after.

python -m tools.offsite_drill [--db test_database] [--scratch kkt_offsite_drill]"""

import asyncio
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402

import storage  # noqa: E402

LIVE = {"voided": {"$ne": True}}


async def tieouts(d) -> dict:
    """Database-level money tie-outs: counts and paise sums of every money collection."""

    async def s(coll, field, q):
        r = (
            await d[coll]
            .aggregate([{"$match": q}, {"$group": {"_id": None, "n": {"$sum": 1}, "p": {"$sum": f"${field}"}}}])
            .to_list(1)
        )
        return {"rows": r[0]["n"], "paise": r[0]["p"]} if r else {"rows": 0, "paise": 0}

    return {
        "bookings": await d.bookings.count_documents({}),
        "active_bookings": await d.bookings.count_documents({"status": "Active"}),
        "payments": await s("payments", "amount_paise", {"status": {"$ne": "Reversed"}}),
        "demands": await s("demands", "total_demand_paise", LIVE),
        "ledger_entries": await s("ledger_entries", "amount_paise", {}),
        "waivers": await s("waivers", "amount_paise", {}),
        "flats": await d.flats.count_documents({}),
        "audit_logs": await d.audit_logs.estimated_document_count(),
    }


async def drill(db_name: str, scratch: str) -> dict:
    cli = AsyncIOMotorClient(os.environ["MONGO_URL"])
    src = cli[db_name]
    off = ((await src.settings.find_one({"key": "last_offsite_backup"})) or {}).get("value")
    if not off:
        return {"ok": False, "reason": "no off-cluster copy recorded yet"}
    with tempfile.NamedTemporaryFile(suffix=".archive.gz", dir="/tmp") as tmp:
        h = hashlib.sha256()
        for chunk in storage.iter_object(off["key"]):
            h.update(chunk)
            tmp.write(chunk)
        tmp.flush()
        if h.hexdigest() != off["sha256"]:
            return {"ok": False, "reason": "downloaded archive sha256 differs", "key": off["key"]}
        await cli.drop_database(scratch)
        subprocess.run(
            ["mongorestore", f"--uri={os.environ['MONGO_URL']}", f"--archive={tmp.name}", "--gzip", "--quiet",
             f"--nsFrom={off['db']}.*", f"--nsTo={scratch}.*"],
            check=True, timeout=1500,
        )  # fmt: skip
    restored = await tieouts(cli[scratch])
    await cli.drop_database(scratch)
    # the source keeps moving after the dump; compare against the dump-time figures recorded with the copy if present,
    # else the live source (a quiet preview: identical)
    source = off.get("tieouts") or await tieouts(src)
    diff = {k: (source[k], restored[k]) for k in source if k != "audit_logs" and source[k] != restored[k]}
    out = {
        "ok": not diff,
        "key": off["key"],
        "bytes": off["bytes"],
        "restored_into": scratch,
        "differences": diff,
        "restored": restored,
        "at": datetime.now(timezone.utc).isoformat(),
    }
    await src.settings.update_one({"key": "last_offsite_drill"}, {"$set": {"value": out}}, upsert=True)
    return out


if __name__ == "__main__":
    a = sys.argv
    name = a[a.index("--db") + 1] if "--db" in a else os.environ["DB_NAME"]
    scratch = a[a.index("--scratch") + 1] if "--scratch" in a else "kkt_offsite_drill"
    r = asyncio.run(drill(name, scratch))
    print(json.dumps(r, indent=2, default=str))
    sys.exit(0 if r["ok"] else 1)
