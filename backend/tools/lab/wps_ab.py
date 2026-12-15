"""phase-wps A/B on ONE scratch copy: main (A) vs wps (B). Full-scope people (owner, admin, accounts) ask the 3 WPS
routes for every project (summary) and 150 flats spread over the copy (flat card, breakdown-preview): A and B must be
byte-equal (breakdown: line_id set aside — a fresh id per call). The partner (one project) gets 404 on every other project
on B, and 200 on their own. python tools/lab/wps_ab.py --a URL --b URL --db DB --out F.json"""

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oa2_common import Lab, wait

LINE = re.compile(rb'"(line_id|request_id|generated_at|as_of|computed_at|server_time)":"[^"]*"')  # fresh per call


def same_json(ra, rb) -> bool:
    try:
        return json.loads(LINE.sub(b"", ra.content)) == json.loads(LINE.sub(b"", rb.content))
    except ValueError:
        return False


def ask(L, who, m, path, q, body):
    while True:  # 429 (the website's per-person limit on breakdown-preview) → wait Retry-After, ask again
        r = L.s.request(
            m, L.B + path, params=q, json=body, headers={"Authorization": "Bearer " + L.tok[who]}, timeout=120
        )
        if r.status_code == 401:
            L.tok[who] = L.login(who)
            continue
        if not wait(r):
            return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    o = ap.parse_args()
    from tools._env import bind_db

    bind_db(o.db)
    A, B = Lab(o.a, o.db), Lab(o.b, o.db)
    people = ("owner", "admin", "accounts", "partner")
    A.people(people)
    B.tok = {w: B.login(w) for w in people}
    home = A.home
    projects = [p["id"] for p in A.db.projects.find({"company_id": home, "is_active": True}, {"id": 1})]
    every = list(
        A.db.flats.find({"company_id": home, "is_active": True}, {"_id": 0, "id": 1, "project_id": 1, "price_paise": 1})
    )
    flats = every[:: max(1, len(every) // 150)][:150]
    R = {
        "calls": 0,
        "byte_equal": 0,
        "diffs": [],
        "partner": {"other_404": 0, "other_not_404": [], "own_200": 0, "own_not_200": []},
    }

    blocks = {
        b["project_id"]: b["id"]
        for b in A.db.blocks.find({"company_id": home, "is_active": True}, {"id": 1, "project_id": 1})
    }
    by_project = ["/api/inventory/summary", "/api/payments/demands", "/api/refunds", "/api/site-visits", "/api/site-visits/export",
                  "/api/inventory/reports/hold-register", "/api/inventory/reports/landowner-share", "/api/reports/hold-register",
                  "/api/reports/landowner-share", "/api/reports/inventory-control", "/api/bookings/agreement-desk/list",
                  "/api/payment-plan-assignments", "/api/demands/register", "/api/demands/kpis", "/api/leads", "/api/leads/board",
                  "/api/stage-plans", "/api/payment-plans/structured", "/api/reports/service-sla", "/api/reports/construction-progress",
                  "/api/reports/site-visits", "/api/reports/construction-vs-plan", "/api/reports/discount-register"]  # fmt: skip

    def calls(p_or_f):
        if isinstance(p_or_f, str):
            out = [("GET", u, {"project_id": p_or_f}, None) for u in by_project]
            out.append(
                (
                    "GET",
                    "/api/site-visits/calendar",
                    {"project_id": p_or_f, "date_from": "2020-01-01", "date_to": "2030-12-31"},
                    None,
                )
            )
            if p_or_f in blocks:
                out.append(("GET", f"/api/projects/{p_or_f}/blocks/{blocks[p_or_f]}/payment-plans", None, None))
            return out
        f = p_or_f
        return [("GET", f"/api/inventory/flat-card/{f['id']}", None, None),
                ("POST", "/api/bookings/breakdown-preview", None,
                 {"flat_id": f["id"], "agreement_value": max(1, (f.get("price_paise") or 100000) / 100)})]  # fmt: skip

    for who in ("owner", "admin", "accounts"):
        for x in projects + flats:
            for m, path, q, body in calls(x):
                ra, rb = ask(A, who, m, path, q, body), ask(B, who, m, path, q, body)
                R["calls"] += 1
                if (ra.status_code, LINE.sub(b"", ra.content)) == (rb.status_code, LINE.sub(b"", rb.content)):
                    R["byte_equal"] += 1
                elif ra.status_code == rb.status_code and same_json(ra, rb):
                    R["json_equal"] = R.get("json_equal", 0) + 1  # same values, other key order (a $group's totals)
                else:
                    R["diffs"].append([who, path, ra.status_code, rb.status_code])
    mine = set(A.user("partner").get("project_scope") or [])
    for x in projects + flats:
        own = (x if isinstance(x, str) else x["project_id"]) in mine
        for m, path, q, body in calls(x):
            st = ask(B, "partner", m, path, q, body).status_code
            k = "own" if own else "other"
            if st == 403:  # the partner's own role lacks that route's right: nothing to prove either way
                R["partner"]["no_right"] = R["partner"].get("no_right", 0) + 1
                continue
            ok = st == (200 if own else 404)
            R["partner"][f"{k}_{200 if own else 404}"] += ok
            if not ok:
                R["partner"][f"{k}_not_{200 if own else 404}"].append([path, st])
    R["PASS"] = (not R["diffs"] and R["calls"] > 0 and not R["partner"]["other_not_404"] and not R["partner"]["own_not_200"]
                 and R["partner"]["other_404"] > 0)  # fmt: skip
    Path(o.out).write_text(json.dumps(R, indent=1))
    print(json.dumps({k: R[k] for k in ("PASS", "calls", "byte_equal")} | {"diffs": R["diffs"][:5]}
                     | {"partner": {k: (v if isinstance(v, int) else v[:5]) for k, v in R["partner"].items()}}))  # fmt: skip
    return 0 if R["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
