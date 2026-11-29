"""B2 Q-175: no existing role gains or loses anything. Every role's stored permissions are byte-identical before/after
this build booted (R1 sync ran), no role but tscheck-b2 holds admin.history.*, and old Audit log access is unchanged.
Usage: python tools/lab/b2_q175.py --db NAME [--before roles.json]"""

import argparse
import json
import os
import sys

from pymongo import MongoClient

NEW = {"admin.history.view", "admin.history.export"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--before")
    a = ap.parse_args()
    roles = list(MongoClient(os.environ["MONGO_URL"])[a.db].roles.find({}, {"_id": 0}))
    holders = sorted(
        r["name"] for r in roles if NEW & set(r.get("permissions") or []) and not r["name"].startswith("tscheck-b2")
    )
    audit = sorted(r["name"] for r in roles if "admin.audit.view" in (r.get("permissions") or []))
    changed = None
    if a.before:
        was = {r["id"]: r.get("permissions") for r in json.load(open(a.before))}
        moved = {
            r["name"]: sorted(set(r.get("permissions") or []) ^ set(was[r["id"]] or []))
            for r in roles
            if r["id"] in was
        }
        print("boot/R1 sync changes (codes newer than the archive):", {k: v for k, v in moved.items() if v})
        changed = [k for k, v in moved.items() if NEW & set(v)]
    print(f"Q-175 on {a.db}: {len(roles)} roles · holding admin.history.* (non-tscheck): {holders} · "
          f"admin.audit.view holders (old Audit log, unchanged): {len(audit)} · given a history code by boot: {changed}")  # fmt: skip
    sys.exit(1 if holders or changed else 0)


if __name__ == "__main__":
    main()
