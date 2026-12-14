"""phase-bka5a Q-1505 (the Q-252 method): website p95 (the Q-252 screens, one measuring client) while 10 phones use
payments at 60 calls a minute each: the list, a detail, the summary, open demands, cheques in hand, payment modes,
the allocation preview, and ≤ 1 % writes (an NEFT receipt with bank + reference, after /unlock). The website-only control makes the same
calls through the website's own routes. ≤ +15 % (Plan ≤ 10 %), app ≤ control + 5 points.
python tools/lab/bka5a_speed.py --base URL --db DB --out F.json [--secs 60]"""

import argparse
import json
import random
import sys
import time
import uuid
from datetime import date
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oa2_speed as S
from oa2_common import BY, V1, Lab

A = V1 + "/sales"
MIX = ((0.25, "/payments"), (0.45, "/payments/{p}"), (0.55, "/payments/summary"), (0.70, "/payments/demands"),
       (0.78, "/payments/cheques-in-hand"), (0.84, "/payment-modes"), (0.99, "preview"), (1.0, "write"))  # fmt: skip


def loaders(L, keys, stop, stats, kind="app"):
    import threading

    bks = [b["id"] for b in L.db.bookings.find({"company_id": L.home, "status": "Active",
                                                 "booking_date": {"$lte": date.today().isoformat()}}, {"id": 1})]  # fmt: skip
    pays = [p["id"] for p in L.db.payments.find({"company_id": L.home}, {"id": 1}).limit(2000)]
    cash = L.db.payment_modes.find_one({"company_id": L.home, "code": "CASH", "is_active": True})["id"]
    neft = L.db.payment_modes.find_one({"company_id": L.home, "code": "NEFT_RTGS", "is_active": True})["id"]
    bank = L.db.bank_accounts.find_one({"company_id": L.home, "is_active": True})["id"]

    def one(key, seed):
        rnd, s = random.Random(seed), requests.Session()
        h = {"Authorization": "Bearer " + (key if kind == "app" else L.tok["admin"]), **({} if kind == "app" else BY)}
        base = L.B + (A if kind == "app" else "/api")
        nxt = time.monotonic()
        while not stop.is_set():
            n = rnd.random()
            path = next(p for c, p in MIX if n < c)
            try:
                if path == "preview":
                    body = {"booking_id": rnd.choice(bks), "amount": 50000, "payment_mode_id": cash}
                    r = s.post(base + "/payments/allocation-preview", json=body, headers=h, timeout=120)
                elif path == "write":
                    if kind == "app":
                        s.post(L.B + V1 + "/unlock", json={"pin": "582913"}, headers=h, timeout=120)
                    body = {"booking_id": rnd.choice(bks), "amount": 100, "payment_mode_id": neft, "bank_account_id": bank,
                            "instrument": {"number": uuid.uuid4().hex[:10], "date": date.today().isoformat()},
                            "payment_date": date.today().isoformat()}  # fmt: skip
                    r = s.post(
                        base + "/payments", json=body, headers={**h, "Idempotency-Key": uuid.uuid4().hex}, timeout=120
                    )
                    stats["writes"] = stats.get("writes", 0) + 1
                else:
                    path = path.format(p=rnd.choice(pays))
                    if kind == "web" and path in ("/payment-modes",):
                        path = "/master" + path
                    r = s.get(base + path, headers=h, timeout=120)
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
    from tools._env import bind_db

    bind_db(a.db)
    L = Lab(a.base, a.db)
    L.db.users.update_many({"pin_phone": {"$regex": "^90000000"}}, {"$unset": {"pin_phone": ""}})  # other labs' phones
    L.people(("owner", "admin"))
    L.db.owner_app_links.update_many(
        {"device_id": {"$regex": "^dev-bka5a-load-"}, "status": "linked"}, {"$set": {"status": "unlinked"}}
    )
    S.loaders = loaders
    keys = [L.link("x", f"dev-bka5a-load-{i:02d}-{uuid.uuid4().hex[:4]}", phone=ph) for i, ph in
            enumerate(p for p in S.clones(L, 4) for _ in range(3))][:10]  # fmt: skip
    t0 = time.time()
    R = {"q1505": S.q248(L, keys, a.secs)}
    q = R["q1505"]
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
