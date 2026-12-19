"""R12b-K (copy only): a content fingerprint of every collection of a lab copy, so a second start-up can be proven to
change nothing. Volatile bookkeeping is left out and named in the output (migrations' done_at/took_s, start-up leases,
sessions, rate buckets, logs). python tools/lab/r12bk_dbhash.py --uri URI --db DB --out F [--cmp OTHER.json]"""

import argparse
import hashlib
import json
from pathlib import Path

from bson import json_util
from pymongo import MongoClient

SKIP_COLLS = {"startup_lease", "leases", "sessions", "rate_limits", "rate_buckets", "request_log", "app_logs", "job_runs"}
SKIP_FIELDS = {"migrations": {"done_at", "took_s"}}


def fingerprint(db) -> dict:
    out = {}
    for name in sorted(db.list_collection_names()):
        if name in SKIP_COLLS or name.startswith("system."):
            continue
        h, n, drop = hashlib.sha256(), 0, SKIP_FIELDS.get(name, set())
        for d in db[name].find({}, sort=[("_id", 1)]):
            for k in drop:
                d.pop(k, None)
            h.update(json_util.dumps(d, sort_keys=True).encode())
            n += 1
        out[name] = {"n": n, "sha": h.hexdigest()[:16]}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--uri", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cmp")
    a = ap.parse_args()
    assert a.uri.startswith("mongodb://127.0.0.1:271"), "a private lab mongod only"
    fp = fingerprint(MongoClient(a.uri)[a.db])
    Path(a.out).write_text(json.dumps({"skipped": sorted(SKIP_COLLS), "skipped_fields": {k: sorted(v) for k, v in SKIP_FIELDS.items()}, "colls": fp}, indent=1))  # fmt: skip
    if a.cmp:
        old = json.loads(Path(a.cmp).read_text())["colls"]
        diff = sorted(k for k in set(old) | set(fp) if old.get(k) != fp.get(k))
        print(json.dumps({"collections": len(fp), "changed": diff}))


if __name__ == "__main__":
    main()
