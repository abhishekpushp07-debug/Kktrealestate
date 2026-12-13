"""phase-wps partner probe (scratch copy): for each website GET route that takes a project id (from wps_sweep.py, plus
the routes WPS fixes), a one-project person (partner, given every right of the Owner's role on this copy so no 403
hides a route) asks with ANOTHER project's id. Leak = partner 200 carrying ids that the Owner's answer for that project
holds and that are not the partner's own answer without the id. python tools/lab/wps_probe.py --base URL --db DB
--routes routes.json --out F.json"""

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oa2_common import Lab, wait

UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")


def ask(L, who, path, q):
    while True:
        r = L.s.get(L.B + path, params=q, headers={"Authorization": "Bearer " + L.tok[who]}, timeout=180)
        if r.status_code == 401:
            L.tok[who] = L.login(who)
            continue
        if not wait(r):
            return r


def main():
    ap = argparse.ArgumentParser()
    for a in ("--base", "--db", "--routes", "--out"):
        ap.add_argument(a, required=True)
    o = ap.parse_args()
    from tools._env import bind_db

    bind_db(o.db)
    import server

    L = Lab(o.base, o.db)
    L.people(("owner", "partner"))
    partner = L.user("partner")
    from permissions import ALL_PERMISSIONS

    L.db.roles.update_one({"id": partner["role_id"]}, {"$set": {"permissions": list(ALL_PERMISSIONS)}})
    import time

    time.sleep(35)  # the rights cache (≤ 30 s) must see the new role before the first ask, or a 403 hides the route
    L.tok["partner"] = L.login("partner")
    mine = (partner.get("project_scope") or [None])[0]
    busiest = L.db.bookings.aggregate([{"$match": {"company_id": L.home, "project_id": {"$ne": mine}}},
                                       {"$group": {"_id": "$project_id", "n": {"$sum": 1}}}, {"$sort": {"n": -1}}, {"$limit": 1}])  # fmt: skip
    other = next(busiest)["_id"]  # the other project with the most bookings, so its rows exist
    blk = L.db.blocks.find_one({"company_id": L.home, "project_id": other}, {"id": 1})["id"]
    want = json.loads(Path(o.routes).read_text())
    out = []
    for w in want:
        r = next((r for r in server.app.routes if getattr(r, "endpoint", None) and r.endpoint.__name__ == w["fn"]
                  and r.endpoint.__module__ == "routers." + w["file"][:-3] and "GET" in r.methods), None)  # fmt: skip
        if not r:
            out.append({**w, "verdict": "no GET route"})
            continue
        path = r.path.replace("{project_id}", other).replace("{block_id}", blk)
        if "{" in path:
            out.append({**w, "url": r.path, "verdict": "skipped: other path params"})
            continue
        q = ({"project_id": other} if "{project_id}" not in r.path else {}) | w.get("q", {})
        own = ask(L, "owner", path, q)
        p = ask(L, "partner", path, q)
        base = ask(L, "partner", path, w.get("q", {})) if "project_id" in q else None
        ids_owner = set(UUID.findall(own.text)) - {other, blk, L.home}
        ids_partner = set(UUID.findall(p.text)) - {other, blk, L.home}
        ids_base = set(UUID.findall(base.text)) if base is not None and base.status_code == 200 else set()
        leaked = sorted((ids_partner & ids_owner) - ids_base) if p.status_code == 200 else []
        mine_r = ask(L, "partner", path.replace(other, mine), {**q, "project_id": mine} if "project_id" in q else q)
        rid = re.compile(r'"(request_id|generated_at|computed_at|as_of)":"[^"]*"')
        same = rid.sub("", p.text) == rid.sub("", own.text) != rid.sub("", mine_r.text)
        fake = ask(L, "owner", path.replace(other, "00000000-0000-4000-8000-000000000000"),
                   {**q, "project_id": "00000000-0000-4000-8000-000000000000"} if "project_id" in q else q)  # fmt: skip
        empty = rid.sub("", own.text) == rid.sub("", fake.text)  # the Owner's answer holds nothing of that project
        if p.status_code == 200 and same and not leaked and not empty:
            leaked = ["(the Owner's answer for that project, word for word)"]
        verdict = ("LEAK" if leaked else "404/403" if p.status_code in (403, 404) else
                   "no other-project rows in the Owner's answer (inconclusive)" if not ids_owner - ids_base else "guarded")  # fmt: skip
        out.append({**w, "url": r.path, "owner": own.status_code, "partner": p.status_code, "leaked_ids": len(leaked),
                    "owner_ids": len(ids_owner), "verdict": verdict})  # fmt: skip
    Path(o.out).write_text(json.dumps(out, indent=1))
    for x in out:
        print(
            x.get("verdict"),
            x["file"],
            x.get("url", x.get("path")),
            x.get("owner"),
            x.get("partner"),
            x.get("leaked_ids"),
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
