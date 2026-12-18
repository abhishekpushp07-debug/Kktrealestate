"""3S REQ-471: one-time estimate of what was written to Emergent File & media storage before the 3S ledger existed.
Storage is shared by the whole organisation (preview + production), so the number is org-wide. Sources: off-cluster
backup copies recorded in job_runs of every local DB, nightly copies implied by the backup history, uploaded / photo
objects still referenced, and the test suite's real uploads (logged full-suite runs × bytes each run wrote).
Run: cd /app/backend && set -a && . ./.env && set +a && python -m tools.storage_estimate [--seed]"""

import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from pymongo import MongoClient

MB = 1024 * 1024
SUITE_RUN_BYTES = 400 * MB + 40 * MB  # 200 MB resumable: 40 × 5 MB parts + the 200 MB file; ~40 MB other upload tests
QA_LOGS = Path("/app/memory/qa")
J4_ADDED = datetime(2026, 11, 20, 12, 22, 33, tzinfo=timezone.utc)  # commit 7b2a2b5 added the 200 MB resumable test


def _full_suite_runs() -> int:
    """Logged full-suite runs (> 900 passed) that could have run the 200 MB test: only logs written after it existed,
    one per distinct mtime minute (several logs are copies of the same run)."""
    seen = set()
    for p in QA_LOGS.rglob("*.log"):
        mt = datetime.fromtimestamp(p.stat().st_mtime, timezone.utc)
        if mt <= J4_ADDED:
            continue
        txt = p.read_text(errors="ignore")
        if any(int(m.group(1)) > 900 for m in re.finditer(r"(\d+) passed", txt)):
            seen.add(mt.strftime("%Y%m%d%H%M"))
    return len(seen)


def estimate() -> dict:
    c = MongoClient(os.environ["MONGO_URL"])
    copies, nightly_days, objs = {}, set(), {}
    for name in c.list_database_names():
        if name in ("admin", "config", "local"):
            continue
        d = c[name]
        for r in d.job_runs.find({"job": "BACKUP"}, {"result": 1, "started_at": 1}):
            off = (r.get("result") or {}).get("offsite") or {}
            if off.get("key"):
                copies[off["key"]] = int(off.get("bytes") or 0)
        first = d.job_runs.find_one({"job": "BACKUP", "result.offsite": {"$exists": True}}, sort=[("started_at", 1)])
        if first and name == os.environ["DB_NAME"]:  # preview copied nightly from the first recorded copy until 3S
            start = datetime.fromisoformat(first["started_at"])
            nightly_days = {(datetime.now(timezone.utc) - start).days}
        for col, field in (("construction_photos", "size"), ("files", "size"), ("uploads", "size")):
            got = list(d[col].aggregate([{"$group": {"_id": None, "b": {"$sum": {"$ifNull": [f"${field}", 0]}}}}]))
            objs[col] = max(objs.get(col, 0), got[0]["b"] if got else 0)  # same seed objects in every DB: once
    avg = (sum(copies.values()) / len(copies)) if copies else 0
    days = max(nightly_days or {0})
    implied = max(0, days - len(copies)) * avg
    runs = _full_suite_runs()
    parts = {
        "backup copies recorded": sum(copies.values()),
        "nightly copies implied (not in kept job history)": int(implied),
        "uploads / photos still referenced": int(sum(objs.values())),
        "test-suite uploads (logged full runs)": runs * SUITE_RUN_BYTES,
    }
    return {
        "bytes": int(sum(parts.values())),
        "objects": len(copies) + runs * 42,
        "parts": parts,
        "not evidenced": "focused runs of the 200 MB resumable test (each ~440 MB) are not logged — add them if known",
        "basis": {
            "copies": len(copies),
            "avg_copy_mb": round(avg / MB, 1),
            "nightly_days": days,
            "full_suite_runs": runs,
        },
        "estimated_at": datetime.now(timezone.utc).isoformat(),
    }


def seed(db, est: dict) -> bool:
    """Write the 'before 3S' line once (idempotent)."""
    r = db.settings.update_one({"key": "storage_before_3s"}, {"$setOnInsert": {"value": est}}, upsert=True)
    return r.upserted_id is not None


if __name__ == "__main__":
    est = estimate()
    print(json.dumps(est, indent=1))
    if "--seed" in sys.argv:
        print("seeded" if seed(MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]], est) else "already seeded")
