"""3V-A REQ-739: restore drill for the Python backup (preview only).
Loads the latest verified backup into a scratch DB, proves its per-collection counts equal the manifest and its Q-96
checksum (tools/checksum_3p.py --stable) equals the source's, then drops the scratch DB.
Usage: python tools/restore_drill_py.py [--file PATH.bson.gz]   (default: download the latest verified primary copy)"""

import asyncio
import gzip
import json
import os
import subprocess
import sys
import tempfile
from datetime import UTC, datetime

import bson
from pymongo import MongoClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
HERE = os.path.dirname(os.path.abspath(__file__))


def restore(path: str, client: MongoClient, scratch: str) -> dict:
    sdb, batch, counts = client[scratch], {}, {}
    with gzip.open(path, "rb") as gz:
        for fr in bson.decode_file_iter(gz):
            batch.setdefault(fr["c"], []).append(fr["d"])
            counts[fr["c"]] = counts.get(fr["c"], 0) + 1
            if len(batch[fr["c"]]) >= 500:
                sdb[fr["c"]].insert_many(batch.pop(fr["c"]), ordered=False)
    for c, docs in batch.items():
        sdb[c].insert_many(docs, ordered=False)
    return counts


def q96(db_name: str) -> str:
    env = {**os.environ, "DB_NAME": db_name}
    return subprocess.run(
        [sys.executable, os.path.join(HERE, "checksum_3p.py"), "--stable"],
        check=False,
        env=env,
        capture_output=True,
        text=True,
    ).stdout.strip()


def main():
    from dotenv import load_dotenv

    load_dotenv(os.path.join(HERE, "..", ".env"))
    client = MongoClient(os.environ["MONGO_URL"])
    src = os.environ["DB_NAME"]
    run = client[src].backup_runs.find_one({"verified": True, "pruned": False}, {"_id": 0}, sort=[("at", -1)])
    if "--file" in sys.argv:
        path, own = sys.argv[sys.argv.index("--file") + 1], False
    else:
        import storage

        fd, path = tempfile.mkstemp(suffix=".bson.gz")
        with os.fdopen(fd, "wb") as f:
            for b in storage.iter_object(run["primary"]["path"]):
                f.write(b)
        own = True
    scratch = f"kkt_restore_drill_{datetime.now(UTC):%Y%m%d%H%M%S}"
    try:
        got = restore(path, client, scratch)
        bad = {c: [n, got.get(c)] for c, n in (run or {}).get("counts", {}).items() if got.get(c, 0) != n}
        a, b = q96(src), q96(scratch)
        out = {
            "backup": (run or {}).get("id"),
            "scratch": scratch,
            "collections": len(got),
            "documents": sum(got.values()),
            "count_mismatch": bad,
            "q96_source": a,
            "q96_restored": b,
            "q96_identical": a == b and bool(a),
            "ok": not bad and a == b and bool(a),
            "at": datetime.now(UTC).isoformat(),
        }
        client[src].settings.update_one(
            {"key": "last_restore_drill_py"}, {"$set": {"value": out}}, upsert=True
        )  # System Health line
        print(json.dumps(out, indent=1))
        return out
    finally:
        client.drop_database(scratch)
        if own:
            os.unlink(path)


if __name__ == "__main__":
    sys.exit(0 if asyncio.run(asyncio.to_thread(main))["ok"] else 1)
