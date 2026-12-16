"""phase-bka3b Q-1467 (the Q-252 method): website p95 (the Q-252 screens, one measuring client) while 10 phones browse
and hold at 60 calls a minute each: 1 % holds + 1 % releases of the phone's own last hold (2 % writes), the rest the
tower grid, the flat card, the current hold and Present. The website-only control makes the same calls through the
website's own routes (Present → the flat card). ≤ +15 % (Plan ≤ 10 %), app ≤ control + 5 points.
python tools/lab/bka3b_speed.py --base URL --db DB --out F.json [--secs 60]"""

import argparse
import json
import random
import sys
import threading
import time
import uuid
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oa2_speed as S
from oa2_common import BY, V1, Lab

A = V1 + "/sales"


def loaders(L, keys, stop, stats, kind="app"):
    fl = list(
        L.db.flats.find({"company_id": L.home, "is_active": True}, {"_id": 0, "id": 1, "block_id": 1, "status": 1})
    )
    free = [f for f in fl if f["status"] == "Available"]
    reason = L.db.hold_reasons.find_one({"company_id": L.home, "is_active": True})["id"]
    lock = threading.Lock()

    def take():
        with lock:
            return free.pop(random.randrange(len(free))) if free else None

    def one(key, seed):
        rnd, s, mine = random.Random(seed), requests.Session(), []
        h = {"Authorization": "Bearer " + (key if kind == "app" else L.tok["admin"]), **({} if kind == "app" else BY)}
        nxt = time.monotonic()
        while not stop.is_set():
            n, f = rnd.random(), rnd.choice(fl)
            m, path, body = "GET", None, None
            if n < 0.01 and (g := take()):
                mine.append(g)
                m, body = "POST", {"reason_id": reason, "hold_days": 1}
                path = f"{A}/flats/{g['id']}/hold" if kind == "app" else "/api/inventory/status"
                if kind != "app":
                    body = {"flat_ids": [g["id"]], "status": "Hold", **body}
            elif n < 0.02 and mine:
                g, m = mine.pop(0), "POST"
                path, body = (
                    (f"{A}/flats/{g['id']}/release", {})
                    if kind == "app"
                    else ("/api/inventory/status", {"flat_ids": [g["id"]], "status": "Available"})
                )
                with lock:
                    free.append(g)
            elif n < 0.35:
                path = f"{A}/towers/{f['block_id']}/grid" if kind == "app" else f"/api/blocks/{f['block_id']}/grid"
            elif n < 0.6:
                path = f"{A}/flats/{f['id']}/card" if kind == "app" else f"/api/inventory/flat-card/{f['id']}"
            elif n < 0.8:
                path = f"{A}/flats/{f['id']}/hold" if kind == "app" else f"/api/inventory/flat-card/{f['id']}"
            else:
                path = f"{A}/flats/{f['id']}/present" if kind == "app" else f"/api/inventory/flat-card/{f['id']}"
            try:
                hh = {**h, "Idempotency-Key": uuid.uuid4().hex} if m == "POST" else h
                r = s.request(m, L.B + path, json=body, headers=hh, timeout=120)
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
    L.db.users.update_many(
        {"pin_phone": {"$regex": "^90000000"}}, {"$unset": {"pin_phone": ""}}
    )  # lab copy: other labs' phones
    L.people(("owner", "admin"))
    L.db.owner_app_links.update_many(
        {"device_id": {"$regex": "^dev-bka3b-load-"}, "status": "linked"}, {"$set": {"status": "unlinked"}}
    )
    S.loaders = loaders
    keys = [L.link("x", f"dev-bka3b-load-{i:02d}-{uuid.uuid4().hex[:4]}", phone=ph) for i, ph in
            enumerate(p for p in S.clones(L, 4) for _ in range(3))][:10]  # fmt: skip
    t0 = time.time()
    R = {"q1467": S.q248(L, keys, a.secs)}
    q = R["q1467"]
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
