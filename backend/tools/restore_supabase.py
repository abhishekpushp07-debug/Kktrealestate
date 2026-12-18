"""B4 REQ-983/984: restore a database from the Supabase copy of a backup — no app, no Emergent store needed.
  python tools/restore_supabase.py --env prod --into kkt_restored            # newest copy of production
  python tools/restore_supabase.py --env preview --run <id> --into kkt_x      # one given backup
Downloads the manifest and every part, checks each part's SHA-256, the whole stream's SHA-256, loads the frames into
the target database (which must not exist yet) and checks the per-collection counts against the manifest.
Needs MONGO_URL plus KKT_SUPABASE_URL / KKT_SUPABASE_KEY of the project that holds the copy. Read-only on Supabase."""

import argparse
import gzip
import hashlib
import json
import os
import sys
import tempfile

import bson
from pymongo import MongoClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.backup_store import DirectStore  # noqa: E402


def find_manifest(st: DirectStore, env: str, run: str | None) -> str:
    """Newest (or the given) backup under {env}/_backups/{date}/{run}/manifest.json."""
    for day in [e["name"] for e in st.list(f"{env}/_backups/") if e.get("id") is None]:
        runs = [e["name"] for e in st.list(f"{env}/_backups/{day}/") if e.get("id") is None]
        if run:
            if run in runs:
                return f"{env}/_backups/{day}/{run}/manifest.json"
            continue
        best = None
        for r in runs:
            try:
                m = json.loads(st.get_sync(f"{env}/_backups/{day}/{r}/manifest.json"))
            except Exception:  # noqa: BLE001 — a folder without a manifest is not a finished copy
                continue
            if best is None or m["at"] > best[0]:
                best = (m["at"], f"{env}/_backups/{day}/{r}/manifest.json")
        if best:
            return best[1]
    raise SystemExit(f"no Supabase backup found under {env}/_backups/" + (f" for run {run}" if run else ""))


def download(st: DirectStore, man: dict, out: str, say=print) -> None:
    whole = hashlib.sha256()
    with open(out, "wb") as f:
        for p in man["parts"]:
            h, n = hashlib.sha256(), 0
            for b in st.iter(p["path"]):
                h.update(b)
                whole.update(b)
                n += len(b)
                f.write(b)
            if n != p["size"] or h.hexdigest() != p["sha256"]:
                raise SystemExit(f"part {p['n']} of {len(man['parts'])} is damaged (SHA-256 differs) — stop")
            say(f"  part {p['n']}/{len(man['parts'])} ok ({n} bytes)")
    if whole.hexdigest() != man["whole_sha256"]:
        raise SystemExit("the reassembled backup's SHA-256 differs from the manifest — stop")


def load(path: str, target, batch: int = 500) -> dict:
    counts, buf = {}, {}
    with gzip.open(path, "rb") as gz:
        for fr in bson.decode_file_iter(gz):
            c = fr["c"]
            buf.setdefault(c, []).append(fr["d"])
            counts[c] = counts.get(c, 0) + 1
            if len(buf[c]) >= batch:
                target[c].insert_many(buf.pop(c), ordered=True)
    for c, docs in buf.items():
        target[c].insert_many(docs, ordered=True)
    return counts


def restore(env: str, into: str, run: str | None = None, st: DirectStore | None = None, say=print) -> dict:
    st = st or DirectStore()
    cl = MongoClient(os.environ["MONGO_URL"])
    if into in cl.list_database_names():
        raise SystemExit(f"database {into} already exists — pick a new name (never restore over a live database)")
    mpath = find_manifest(st, env, run)
    man = json.loads(st.get_sync(mpath))
    say(f"backup {man['id']} of {man['at']} · {man['size']} bytes · {len(man['parts'])} parts · {man['total']} records")
    fd, tmp = tempfile.mkstemp(prefix="kkt-restore-", suffix=".bson.gz", dir="/tmp")
    os.close(fd)
    try:
        download(st, man, tmp, say)
        say("  every part and the whole stream match the manifest")
        got = load(tmp, cl[into])
    finally:
        os.unlink(tmp)
    want = {c: n for c, n in man["counts"].items() if n}
    bad = sorted(c for c in set(got) | set(want) if got.get(c, 0) != want.get(c, 0))
    if bad:
        raise SystemExit(f"counts differ after loading: {', '.join(bad[:10])}")
    say(f"restored {sum(got.values())} records in {len(got)} collections into {into}; counts equal the manifest")
    return {"manifest": mpath, "id": man["id"], "parts": len(man["parts"]), "counts": got}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--env", choices=["prod", "preview"], required=True)
    ap.add_argument("--into", required=True)
    ap.add_argument("--run")
    a = ap.parse_args()
    restore(a.env, a.into, a.run)
