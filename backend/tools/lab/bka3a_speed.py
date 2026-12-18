"""phase-bka3a Q-1460 (the Q-252 method): website p95 (the Q-252 screens, one measuring client) while 10 phones work
on customers at 60 calls a minute each: searches, check-duplicate, customer opens, and --create of the calls are creates
(default 2 %, ~1.2 a minute per phone, on the writer lane). ≤ +15 % (Plan ≤ 10 %). Arms interleaved twice: base → app (10 phones) →
control (website users making the same calls through the website's own routes).
python tools/lab/bka3a_speed.py --base URL --db DB --out F.json [--secs 60]"""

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

C = V1 + "/sales/customers"
CREATE = 0.02  # --create: share of calls that create a customer (0.02 → ~1.2 creates a minute per phone)


def loaders(L, keys, stop, stats, kind="app"):
    rows = list(
        L.db.customers.find({"company_id": L.home, "is_active": True}, {"id": 1, "full_name": 1, "phone": 1}).limit(
            2000
        )
    )

    def pick(rnd):
        n, r = rnd.random(), rnd.choice(rows)
        if n < CREATE:  # creates a minute per phone = 60 × CREATE
            body = {"full_name": f"Speed {uuid.uuid4().hex[:8]}", "phone": f"9{uuid.uuid4().int % 10**9:09d}"}
            return ("POST", C, "/api/customers", None, body)
        if n < 0.55:
            q = {"search": r["full_name"].split()[0][:4]}
            return ("GET", C, "/api/customers", q, None)
        if n < 0.75:
            return ("GET", C + "/check-duplicate", "/api/customers/check-duplicate", {"phone": r["phone"]}, None)
        return ("GET", f"{C}/{r['id']}", f"/api/customers/{r['id']}", None, None)

    def one(key, seed):
        rnd, s = random.Random(seed), requests.Session()
        nxt = time.monotonic()
        while not stop.is_set():
            m, app, web, q, body = pick(rnd)
            try:
                if kind == "app":
                    if q and "search" in q:
                        q = {"q": q["search"]}
                    h = {"Authorization": "Bearer " + key, "Idempotency-Key": uuid.uuid4().hex}
                    r = s.request(m, L.B + app, params=q, json=body, headers=h, timeout=120)
                else:
                    h = {"Authorization": "Bearer " + L.tok["admin"], **BY}
                    r = s.request(m, L.B + web, params=q, json=body, headers=h, timeout=120)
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
    ap.add_argument("--create", type=float, default=CREATE)
    a = ap.parse_args()
    globals()["CREATE"] = a.create
    L = Lab(a.base, a.db)
    L.db.users.update_many(
        {"pin_phone": {"$regex": "^90000000"}}, {"$unset": {"pin_phone": ""}}
    )  # lab copy: the other labs' PIN phones
    L.people(("owner", "admin"))
    L.db.owner_app_links.update_many({"device_id": {"$regex": "^dev-bka3a-load-"}, "status": "linked"},
                                     {"$set": {"status": "unlinked"}})  # lab copy: earlier runs' phones  # fmt: skip
    S.loaders = loaders
    keys = [L.link("x", f"dev-bka3a-load-{i:02d}-{uuid.uuid4().hex[:4]}", phone=ph) for i, ph in
            enumerate(p for p in S.clones(L, 4) for _ in range(3))][:10]  # fmt: skip
    t0 = time.time()
    R = {"q1460": S.q248(L, keys, a.secs)}
    q = R["q1460"]
    R["seconds"] = round(time.time() - t0)
    R["PASS"] = q["all_change_pct"] <= 15 and set(q["load_calls"]) <= {200, 201}
    R["PLAN"] = q["all_change_pct"] <= 10
    Path(a.out).write_text(json.dumps(R, indent=1))
    print(json.dumps({"PASS": R["PASS"], "PLAN": R["PLAN"], "all_change_pct": q["all_change_pct"],
                      "all_web_change_pct": q["all_web_change_pct"], "all_base_p95": q["all_base_p95"],
                      "all_load_p95": q["all_load_p95"], "load_calls": q["load_calls"], "web_calls": q["web_calls"]}))  # fmt: skip
    return 0 if R["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
