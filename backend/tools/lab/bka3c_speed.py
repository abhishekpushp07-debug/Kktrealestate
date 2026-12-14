"""phase-bka3c Q-1472 (the Q-252 method): website p95 (the Q-252 screens, one measuring client) while 10 phones run the
booking wizard and browse at 60 calls a minute each: ≤ 1 % creates (each after its /unlock), the rest the wizard's reads
(price card, plans, booking settings, parking, sales people) and browsing (tower grid, flat card). The website-only
control makes the same calls through the website's own routes. ≤ +15 % (Plan ≤ 10 %), app ≤ control + 5 points.
python tools/lab/bka3c_speed.py --base URL --db DB --out F.json [--secs 60]"""

import argparse
import json
import random
import sys
import threading
import time
import uuid
from datetime import date
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oa2_speed as S
from oa2_common import BY, PIN, V1, Lab

A = V1 + "/sales"


def loaders(L, keys, stop, stats, kind="app"):
    fl = list(L.db.flats.find({"company_id": L.home, "is_active": True}, {"_id": 0, "id": 1, "block_id": 1,
                                                                            "project_id": 1, "status": 1}))  # fmt: skip
    q = {"company_id": L.home, "status": "Available", "is_active": True, "cost_ready": True, "price_paise": {"$gt": 0}}
    free = [f for f in L.db.flats.find(q, {"_id": 0, "id": 1}) if f]
    cust = [c["id"] for c in L.db.customers.find({"company_id": L.home, "is_active": True}, {"id": 1}).limit(300)]
    lock = threading.Lock()

    def take():
        with lock:
            return free.pop(random.randrange(len(free))) if free else None

    def one(key, seed):
        rnd, s = random.Random(seed), requests.Session()
        h = {"Authorization": "Bearer " + (key if kind == "app" else L.tok["admin"]), **({} if kind == "app" else BY)}
        nxt = time.monotonic()
        while not stop.is_set():
            n, f = rnd.random(), rnd.choice(fl)
            m, path, body = "GET", None, None
            if n < 0.01 and (g := take()):
                m = "POST"
                body = {"flat_id": g["id"], "customer_id": rnd.choice(cust), "booking_date": date.today().isoformat(),
                        "price": {"p5": 0}}  # fmt: skip
                if kind == "app":
                    s.post(L.B + V1 + "/unlock", json={"pin": PIN}, headers=h, timeout=120)
                path = f"{A}/bookings" if kind == "app" else "/api/bookings"
            elif n < 0.2:
                m, body = "POST", {}
                path = f"{A}/flats/{f['id']}/price" if kind == "app" else f"/api/flat-cost/{f['id']}/price"
            elif n < 0.32:
                path = (f"{A}/flats/{f['id']}/plans" if kind == "app"
                        else f"/api/projects/{f['project_id']}/blocks/{f['block_id']}/payment-plans")  # fmt: skip
            elif n < 0.4:
                path = f"{A}/settings/bookings" if kind == "app" else "/api/settings/bookings"
            elif n < 0.48:
                path = (f"{A}/parking?project_id={f['project_id']}" if kind == "app"
                        else f"/api/parking?project_id={f['project_id']}")  # fmt: skip
            elif n < 0.55:
                path = f"{A}/sales-users" if kind == "app" else "/api/customers/rm-options"
            elif n < 0.78:
                path = f"{A}/towers/{f['block_id']}/grid" if kind == "app" else f"/api/blocks/{f['block_id']}/grid"
            else:
                path = f"{A}/flats/{f['id']}/card" if kind == "app" else f"/api/inventory/flat-card/{f['id']}"
            try:
                hh = {**h, "Idempotency-Key": uuid.uuid4().hex} if m == "POST" else h
                r = s.request(m, L.B + path, json=body, headers=hh, timeout=120)
                k = f"create {r.status_code}" if path.endswith(("/sales/bookings", "/api/bookings")) else r.status_code
                stats[k] = stats.get(k, 0) + 1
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
        {"device_id": {"$regex": "^dev-bka3c-load-"}, "status": "linked"}, {"$set": {"status": "unlinked"}}
    )
    S.loaders = loaders
    keys = [L.link("x", f"dev-bka3c-load-{i:02d}-{uuid.uuid4().hex[:4]}", phone=ph) for i, ph in
            enumerate(p for p in S.clones(L, 4) for _ in range(3))][:10]  # fmt: skip
    t0 = time.time()
    R = {"q1472": S.q248(L, keys, a.secs)}
    q = R["q1472"]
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
