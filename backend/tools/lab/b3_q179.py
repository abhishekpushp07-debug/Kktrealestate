"""B3 Q-179: every existing user's access, and the stored users / roles, are identical with this build vs phase-b2-r1.
Dumps, for one DB, each user's effective access (rbac.resolve of the code tree it runs from) and a digest of every
user / role document without the B3-only fields. Run it from HEAD and from a phase-b2-r1 worktree, then --compare.
Usage: python tools/lab/b3_q179.py --db NAME --out FILE  |  --compare A.json B.json [C.json …]"""

import argparse
import asyncio
import hashlib
import json
import os
import sys

B3_FIELDS = {"pin_hash", "pin_phone", "pin_temp", "pin_failed", "pin_fail_since", "pin_locked_until", "pin_changed_at",
             "login_kind", "staff_request_id"}  # fmt: skip


def _digest(d: dict) -> str:
    return hashlib.sha256(json.dumps({k: v for k, v in d.items() if k not in B3_FIELDS}, sort_keys=True,
                                     default=str).encode()).hexdigest()  # fmt: skip


async def dump(db_name: str, out: str):
    os.environ["DB_NAME"] = db_name
    sys.path.insert(0, os.getcwd())
    from db import db
    from services import rbac

    users = await db.users.find({"login_kind": {"$ne": "phone"}}, {"_id": 0}).to_list(None)
    rv = (await db.settings.find_one({"key": "roles_version"}) or {}).get("value", 0)
    res = {"users": {}, "docs": {}, "roles": {}}
    for u in users:
        e = await rbac.resolve(u, rv, "2026-11-30T00:00:00+00:00")
        res["users"][u["id"]] = {"perms": sorted(e["permissions"]), "roles": e["role_names"], "super": e["is_super"]}
        res["docs"][u["id"]] = _digest(u)
    for r in await db.roles.find({}, {"_id": 0}).to_list(None):
        res["roles"][r["id"]] = _digest({k: v for k, v in r.items() if k != "updated_at"})  # boot time differs
    json.dump(res, open(out, "w"))
    print(f"{db_name}: {len(users)} users, {len(res['roles'])} roles -> {out}")


def compare(files: list[str]) -> int:
    base, bad = json.load(open(files[0])), 0
    for f in files[1:]:
        o = json.load(open(f))
        for part in ("users", "docs", "roles"):
            diff = sorted(k for k in set(base[part]) | set(o[part]) if base[part].get(k) != o[part].get(k))
            bad += len(diff)
            print(f"{files[0]} vs {f} · {part}: {len(base[part])} compared, {len(diff)} differ {diff[:5]}")
    return 1 if bad else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db")
    ap.add_argument("--out")
    ap.add_argument("--compare", nargs="+")
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)
    if a.compare:
        sys.exit(compare(a.compare))
    asyncio.run(dump(a.db, a.out))
