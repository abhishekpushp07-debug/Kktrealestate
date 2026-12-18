"""ACC1 twins: the same access edits on two fresh copies (old server vs new); then the person's roles, scope, direct rows,
effective rights and the access audit rows, normalised. python tools/lab/acc1_twin.py --base URL --db DB --out F.json"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bka5a_lab import setup


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)  # a copy only
    L = setup(a)
    u = L.user("sales")
    roles = u.get("role_ids") or [u["role_id"]]
    other = L.db.roles.find_one({"id": {"$nin": roles}, "company_id": L.home}, sort=[("id", 1)])["id"]
    proj = L.db.projects.find_one({"company_id": L.home}, sort=[("id", 1)])["id"]
    D = lambda c, e: {"code": c, "effect": e, "reason": f"acc1 twin {e}"}
    edits = [
        {"role_ids": roles, "direct": [D("sales.customer.view", "deny")]},
        {"role_ids": roles, "direct": [D("sales.customer.view", "allow"), D("sales.customer.export", "deny")]},
        {"role_ids": [*roles, other], "direct": [D("sales.customer.export", "deny")]},
        {"role_ids": roles, "project_scope": [proj], "direct": []},
        {
            "role_ids": roles,
            "project_scope": [],
            "direct": [D("sales.customer.view", "deny"), D("sales.customer.export", "allow")],
        },
    ]
    calls = [L.call("PUT", f"/api/admin/access/users/{u['id']}", L.tok["owner"], e)[0] for e in edits]
    view = L.call("GET", f"/api/admin/access/users/{u['id']}", L.tok["owner"])[1]
    doc = L.db.users.find_one(
        {"id": u["id"]}, {"_id": 0, "role_ids": 1, "role_id": 1, "project_scope": 1, "version": 1}
    )
    direct = sorted(({k: d.get(k) for k in ("code", "effect", "reason", "expires_at")} for d in L.db.user_direct_permissions.find({"user_id": u["id"]})),
                    key=lambda d: d["code"])  # fmt: skip
    audit = [
        {k: x.get(k) for k in ("action", "before", "after")}
        for x in L.db.audit_logs.find({"entity_id": u["id"], "action": "user.access_update"}).sort("created_at", 1)
    ]
    keep = {k: view.get(k) for k in ("effective", "role_names", "project_scope") if isinstance(view, dict)}
    out = {"calls": calls, "user": doc, "direct": direct, "view": keep, "audit": audit}
    Path(a.out).write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({"calls": calls, "direct": direct}))


if __name__ == "__main__":
    main()
