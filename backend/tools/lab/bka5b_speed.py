"""phase-bka5b Q-1543 (the Q-252 method): website p95 (the Q-252 screens, one measuring client) while 10 phones each
open a booking document every 10 s (statement, cost sheet, allotment, receipt or demand letter: request + file) and
browse the booking list / a booking in the other seconds. The website-only control opens the same PDFs through the
website's own routes and browses the same screens. ≤ +15 % (Plan ≤ 10 %), app ≤ control + 5 points.
python tools/lab/bka5b_speed.py --base URL --db DB --out F.json [--secs 60]"""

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
DOCS = ("statement", "cost_sheet", "allotment", "receipt", "demand_letter")
WEB = {"statement": "/bookings/{b}/statement.pdf", "cost_sheet": "/bookings/{b}/cost-sheet.pdf",
       "allotment": "/bookings/{b}/allotment.pdf", "receipt": "/payments/{p}/receipt.pdf",
       "demand_letter": "/bookings/{b}/demands/{d}/letter.pdf"}  # fmt: skip


def loaders(L, keys, stop, stats, kind="app"):
    import threading

    q = {"company_id": L.home, "status": "Active", "booking_date": {"$lte": date.today().isoformat()}}
    bks = [b["id"] for b in L.db.bookings.find(q, {"id": 1})]
    pays = [(p["id"], p["booking_id"]) for p in L.db.payments.find({"company_id": L.home, "booking_id": {"$in": bks}},
                                                                    {"id": 1, "booking_id": 1}).limit(2000)]  # fmt: skip
    dems = [(x["id"], x["booking_id"]) for x in L.db.demands.find({"company_id": L.home, "booking_id": {"$in": bks}},
                                                                  {"id": 1, "booking_id": 1}).limit(2000)]  # fmt: skip

    def one(key, seed):
        rnd, s = random.Random(seed), requests.Session()
        h = {"Authorization": "Bearer " + (key if kind == "app" else L.tok["admin"]), **({} if kind == "app" else BY)}
        base = L.B + (A if kind == "app" else "/api")
        nxt, tick = time.monotonic(), seed
        while not stop.is_set():
            tick += 1
            try:
                if tick % 10 == 0:  # a document
                    k, b = rnd.choice(DOCS), rnd.choice(bks)
                    p, _ = rnd.choice(pays)
                    d, db_ = rnd.choice(dems)
                    ids = {"receipt": {"payment_id": p}, "demand_letter": {"booking_id": db_, "demand_id": d}}.get(
                        k, {"booking_id": b}
                    )
                    if kind == "app":
                        r = s.post(base + "/documents/request", json={"kind": k, **ids}, headers=h, timeout=120)
                        if r.status_code == 200:
                            r = s.get(L.B + r.json()["file"], headers=h, timeout=120)
                    else:
                        r = s.get(base + WEB[k].format(b=ids.get("booking_id"), p=p, d=d), headers=h, timeout=120)
                    stats["docs"] = stats.get("docs", 0) + 1
                else:  # browse
                    path = "/bookings" if rnd.random() < 0.5 else f"/bookings/{rnd.choice(bks)}"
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
        {"device_id": {"$regex": "^dev-bka5b-load-"}, "status": "linked"}, {"$set": {"status": "unlinked"}}
    )
    S.loaders = loaders
    keys = [L.link("x", f"dev-bka5b-load-{i:02d}-{uuid.uuid4().hex[:4]}", phone=ph) for i, ph in
            enumerate(p for p in S.clones(L, 4) for _ in range(3))][:10]  # fmt: skip
    t0 = time.time()
    R = {"q1543": S.q248(L, keys, a.secs)}
    q = R["q1543"]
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
