"""B4 REQ-983 / Q-184 restore drill (lab): back up a static source DB to REAL Supabase parts (preview project, preview/
folder only), restore them into a scratch DB with tools/restore_supabase.py, prove counts + Q-96 checksum equal the
source, then delete the drill's objects and drop the scratch DB.
  python tools/lab/b4_drill.py --src kkt_b4_src [--part-mb 5]"""

import argparse
import asyncio
import json
import os
import resource
import subprocess
import sys
import time
import uuid
from datetime import UTC, datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from pymongo import MongoClient  # noqa: E402

from services import backup_offsite as off  # noqa: E402
from services import backup_py  # noqa: E402
from tools.backup_store import DirectStore  # noqa: E402
from tools.restore_supabase import restore  # noqa: E402


def q96(db: str) -> str:
    env = os.environ | {"DB_NAME": db}
    return subprocess.run([sys.executable, "tools/checksum_3p.py"], env=env, capture_output=True, text=True).stdout


def main(src: str, part_mb: float | None) -> int:
    if part_mb:
        os.environ["SUPABASE_BACKUP_PART_MB"] = str(part_mb)
    st, cl = DirectStore(), MongoClient(os.environ["MONGO_URL"])
    rid, date = "drill-" + uuid.uuid4().hex[:8], datetime.now(UTC).astimezone(backup_py.IST).strftime("%Y-%m-%d")
    prefix, scratch = f"preview/_backups/{date}/{rid}", f"kkt_b4_scratch_{rid[6:]}"
    t0 = time.time()
    d = backup_py.dump(cl[src])
    parts: list[dict] = []
    try:
        man = {k: d[k] for k in ("counts", "db_counts", "sha256", "size")} | {"id": rid, "db": src, "env": "preview"}
        man |= {"at": datetime.now(UTC).isoformat(), "total": sum(d["counts"].values())}
        parts = off.upload(st, d, prefix)
        man |= {"parts": parts, "part_limit": off.part_limit(), "whole_sha256": d["sha256"]}
        asyncio.run(st.put(f"{prefix}/manifest.json", json.dumps(man).encode()))
        print(
            f"{src}: {d['size']} bytes in {len(parts)} parts (limit {off.part_limit()}) uploaded in {time.time() - t0:.1f} s"
        )
        print("verify:", off.verify(st, parts, d["sha256"], d["counts"]) or "every part + whole stream + counts ok")
        r = restore("preview", scratch, rid, st, say=lambda m: print("  " + m))
        diff = [c for c in d["counts"] if cl[src][c].count_documents({}) != cl[scratch][c].count_documents({})]
        a, b = q96(src), q96(scratch)
        print(f"Q-184 collections whose count differs source vs restored: {len(diff)} {diff[:5]}")
        print(f"Q-96 checksum source == restored: {a == b and bool(a.strip())}")
        print(
            f"parts restored: {r['parts']} · peak RSS of the drill process {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024} MB"
        )
        return 0 if not diff and a == b else 1
    finally:
        os.unlink(d["path"])
        asyncio.run(st.delete([p["path"] for p in parts] + [f"{prefix}/manifest.json"]))
        left = [e["name"] for e in st.list(f"{prefix}/")]
        cl.drop_database(scratch)
        print(f"cleanup: drill objects left in Supabase {left} · scratch {scratch} dropped")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--part-mb", type=float)
    a = ap.parse_args()
    sys.exit(main(a.src, a.part_mb))
