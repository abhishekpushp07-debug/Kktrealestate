"""B1b Q-168: every existing user's per-report access (open + export, ALL reports) is identical under the release-2
rule (shared codes only) and the B1b rule (own code OR shared code); R1 sync added no own code to any role.
Usage: python tools/lab/b1b_q168.py --db NAME [--before roles.json]"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from pymongo import MongoClient  # noqa: E402

from permissions import ALL_PERMISSIONS, canonical  # noqa: E402
from report_codes import OWN_CODES, POWERFUL  # noqa: E402
from reports_v3.registry import REGISTRY  # noqa: E402
from services.report_access import UNIVERSAL_SHARED, may_export, may_open, powerful_shared  # noqa: E402


def old_open(perms, rid):
    if rid == "universal":
        return UNIVERSAL_SHARED in perms
    if rid in REGISTRY:
        s = REGISTRY[rid]
        return any(canonical(p) in perms for p in (s["permission"], *s.get("permission_any", ())))
    return any(canonical(p) in perms for p in powerful_shared(rid))


def old_export(perms, key):
    s = REGISTRY[key]
    return s["export_permission"] in perms or any(p in perms for p in s.get("export_any", ()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--before")
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)
    db = MongoClient(os.environ["MONGO_URL"])[a.db]
    roles = {r["id"]: r for r in db.roles.find({}, {"_id": 0})}
    rids = [c for c, _n in POWERFUL] + sorted(REGISTRY) + ["universal"]
    held = sorted({r["name"] for r in roles.values() if set(r.get("permissions") or []) & OWN_CODES})
    users, diffs = 0, []
    for u in db.users.find({}, {"_id": 0, "id": 1, "email": 1, "role_id": 1, "role_ids": 1, "is_super_admin": 1}):
        ids = u.get("role_ids") or ([u["role_id"]] if u.get("role_id") else [])
        if u.get("is_super_admin") or any(roles.get(i, {}).get("name") == "Super Admin" for i in ids):
            perms = set(ALL_PERMISSIONS)
        else:
            perms = {p for i in ids for p in (roles.get(i, {}).get("permissions") or [])}
            for g in db.user_direct_permissions.find({"user_id": u["id"]}, {"_id": 0}):
                (perms.discard if g.get("effect") == "deny" else perms.add)(g["code"])
        users += 1
        for rid in rids:
            spec = REGISTRY.get(rid)
            if old_open(perms, rid) != may_open(perms, rid, spec):
                diffs.append((u["email"], rid, "open"))
            if spec and old_export(perms, rid) != may_export(perms, rid, spec):
                diffs.append((u["email"], rid, "export"))
    same = None
    if a.before:
        was = {r["id"]: set(r.get("permissions") or []) for r in json.load(open(a.before))}
        moved = {roles[i]["name"]: set(roles[i].get("permissions") or []) ^ was[i] for i in was if i in roles}
        print("boot/R1 sync changes (release-2's own sync of codes newer than the archive):",
              {k: sorted(v) for k, v in moved.items() if v})  # fmt: skip
        same = [k for k, v in moved.items() if v & OWN_CODES or v - set(ALL_PERMISSIONS)]
    print(f"Q-168 on {a.db}: {len(roles)} roles, {users} users × {len(rids)} reports — {len(diffs)} differences "
          f"{diffs[:5]} · roles holding an own code: {held} · roles given an own code / removed code by boot: {same}")  # fmt: skip
    sys.exit(1 if diffs or held or same else 0)


if __name__ == "__main__":
    main()
