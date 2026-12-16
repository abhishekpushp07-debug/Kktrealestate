"""phase-bka3d Q-1475 (the Q-252 method): website p95 (the Q-252 screens, one measuring client) while 10 phones read
bookings at 60 calls a minute each: the list (full / compact, a search), the detail, the bundle, the ledger, actions,
plan-timeline, demands and cash-band (each the first part, as the app opens a screen). The website-only control makes
the same reads through the website's own routes. ≤ +15 % (Plan ≤ 10 %), app ≤ control + 5 points.
python tools/lab/bka3d_speed.py --base URL --db DB --out F.json [--secs 60]"""

import argparse
import json
import random
import sys
import time
import uuid
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oa2_speed as S
from oa2_common import BY, V1, Lab

A = V1 + "/sales/bookings"
MIX = ((0.15, ""), (0.25, "/{b}"), (0.40, "/{b}/bundle"), (0.55, "/{b}/ledger"), (0.65, "/{b}/actions"),
       (0.75, "/{b}/plan-timeline"), (0.85, "/{b}/demands"), (0.90, "/{b}/cash-band"), (1.0, "?"))  # fmt: skip


def loaders(L, keys, stop, stats, kind="app"):
    import threading

    bks = [b["id"] for b in L.db.bookings.find({"company_id": L.home}, {"id": 1})]

    def one(key, seed):
        rnd, s = random.Random(seed), requests.Session()
        h = {"Authorization": "Bearer " + (key if kind == "app" else L.tok["admin"]), **({} if kind == "app" else BY)}
        nxt = time.monotonic()
        while not stop.is_set():
            n, b = rnd.random(), rnd.choice(bks)
            path = next(p for c, p in MIX if n < c)
            params = None
            if path == "?":  # the list: compact view, a search
                path, params = "", {"view": "compact", "search": "BK-"}
            path = path.format(b=b)
            if kind == "web" and path.endswith("/demands"):
                path = path.removesuffix("/demands")  # the website's demands table is the detail's
            try:
                r = s.get(L.B + (A if kind == "app" else "/api/bookings") + path, params=params, headers=h, timeout=120)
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
    L.db.users.update_many({"pin_phone": {"$regex": "^90000000"}}, {"$unset": {"pin_phone": ""}})  # other labs' phones
    L.people(("owner", "admin"))
    L.db.owner_app_links.update_many(
        {"device_id": {"$regex": "^dev-bka3d-load-"}, "status": "linked"}, {"$set": {"status": "unlinked"}}
    )
    S.loaders = loaders
    keys = [L.link("x", f"dev-bka3d-load-{i:02d}-{uuid.uuid4().hex[:4]}", phone=ph) for i, ph in
            enumerate(p for p in S.clones(L, 4) for _ in range(3))][:10]  # fmt: skip
    t0 = time.time()
    R = {"q1475": S.q248(L, keys, a.secs)}
    q = R["q1475"]
    R["seconds"] = round(time.time() - t0)
    R["PASS"] = q["all_change_pct"] <= 15 and q["all_change_pct"] <= q["all_web_change_pct"] + 5
    R["PLAN"] = q["all_change_pct"] <= 10
    Path(a.out).write_text(json.dumps(R, indent=1))
    print(json.dumps({"PASS": R["PASS"], "PLAN": R["PLAN"], "all_change_pct": q["all_change_pct"],
                      "all_web_change_pct": q["all_web_change_pct"], "all_base_p95": q["all_base_p95"],
                      "all_load_p95": q["all_load_p95"], "load_calls": q["load_calls"], "web_calls": q["web_calls"]}))  # fmt: skip
    return 0 if R["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
