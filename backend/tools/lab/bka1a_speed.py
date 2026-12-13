"""phase-bka1a Q-1456 (the Q-252 method): website p95 (the Q-252 screens, one measuring client) while 10 phones browse
the inventory (projects, towers, tower grids with their floor pages, flat cards; since BKA1b also Present) at 60 calls
a minute each, ≤ +15 %
(Plan ≤ 10 %). Arms interleaved twice: base → app (10 phones) → control (10 website users making the same reads through
the website's own routes). python tools/lab/bka1a_speed.py --base URL --db DB --out F.json [--secs 60]"""

import argparse
import json
import random
import sys
import threading
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oa2_speed as S
from oa2_common import BY, V1, Lab

SALES = V1 + "/sales"


def loaders(L, keys, stop, stats, kind="app"):
    home = L.home
    proj = [p["id"] for p in L.db.projects.find({"company_id": home, "is_active": True}, {"id": 1})]
    towers = [b["id"] for b in L.db.blocks.find({"company_id": home, "is_active": True}, {"id": 1})]
    flats = [f["id"] for f in L.db.flats.find({"company_id": home, "is_active": True}, {"id": 1}).limit(5000)]

    def pick(rnd):
        n = rnd.random()
        if n < 0.1:
            return ("/projects", "/projects", {"page_size": 50})
        if n < 0.2:
            p = rnd.choice(proj)
            return (f"/projects/{p}/towers", "/blocks", {"project_id": p, "page_size": 50})
        if n < 0.5:
            b = rnd.choice(towers)
            return (f"/towers/{b}/grid", f"/blocks/{b}/grid", {})
        f = rnd.choice(flats)
        if n < 0.75:  # BKA1b: Present (control: the website's card of the same flat)
            return (f"/flats/{f}/present", f"/inventory/flat-card/{f}", {})
        return (f"/flats/{f}/card", f"/inventory/flat-card/{f}", {})

    def one(key, seed):
        rnd, s = random.Random(seed), requests.Session()
        nxt = time.monotonic()
        while not stop.is_set():
            app, web, q = pick(rnd)
            try:
                if kind == "app":
                    r = s.get(L.B + SALES + app, params=q, headers={"Authorization": "Bearer " + key}, timeout=120)
                else:  # control: the same reads by website users through the website's own routes
                    r = s.get(L.B + "/api" + web, params=q, headers={"Authorization": "Bearer " + L.tok["admin"], **BY},
                              timeout=120)  # fmt: skip
                stats[r.status_code] = stats.get(r.status_code, 0) + 1
            except requests.RequestException:
                stats["conn_error"] = stats.get("conn_error", 0) + 1
            nxt += 1.0
            time.sleep(max(0, nxt - time.monotonic()))

    return [threading.Thread(target=one, args=(k, i), daemon=True) for i, k in enumerate(keys)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--secs", type=int, default=60)
    a = ap.parse_args()
    L = Lab(a.base, a.db)
    L.people(("owner", "admin"))
    S.loaders = loaders
    keys = [L.link("x", f"dev-bka1a-load-{i:02d}", phone=ph) for i, ph in
            enumerate(p for p in S.clones(L, 4) for _ in range(3))][:10]  # fmt: skip
    t0 = time.time()
    R = {"q1456": S.q248(L, keys, a.secs)}
    q = R["q1456"]
    R["seconds"] = round(time.time() - t0)
    R["PASS"] = q["all_change_pct"] <= 15 and set(q["load_calls"]) == {200}
    R["PLAN"] = q["all_change_pct"] <= 10
    Path(a.out).write_text(json.dumps(R, indent=1))
    print(json.dumps({"PASS": R["PASS"], "PLAN": R["PLAN"], "all_change_pct": q["all_change_pct"],
                      "all_web_change_pct": q["all_web_change_pct"], "all_base_p95": q["all_base_p95"],
                      "all_load_p95": q["all_load_p95"], "load_calls": q["load_calls"], "web_calls": q["web_calls"]}))  # fmt: skip
    return 0 if R["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
