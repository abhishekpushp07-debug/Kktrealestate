"""phase-bk2 Q-232: p95 ms of demand raise, waiver approve and visit book, Release 7 vs BK2, interleaved request by
request (A, B, B, A, …) on two prepared scratch copies (bk2_race_lab.py --bursts 1 run on each first).
python tools/lab/bk2_speed_ab.py --a http://127.0.0.1:8046 --adb kkt_bk2_sp_a --b http://127.0.0.1:8047 --bdb kkt_bk2_sp_b \
  --who TS7101:9876571001:582913 --rounds 40 --out F.json"""

import argparse
import json
import sys
import time
import uuid
from datetime import date, timedelta
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
BY = {"x-rate-limit-bypass": "kkt-test-bypass-local"}


def arm(base, dbname, who, client):
    code, ph, pin = who.split(":")
    tok = requests.post(base + "/api/auth/staff/login", json={"code": code, "phone": ph, "pin": pin}, headers=BY,
                        timeout=60).json()["access_token"]  # fmt: skip
    db = client[dbname]
    cid = db.companies.find_one({"company_code": code})["id"]
    proj = db.projects.find_one({"company_id": cid, "code": "BK2P"})
    plan = db.payment_plans.find_one({"company_id": cid, "code": "BK2D"})
    books = [b for b in db.bookings.find({"company_id": cid, "payment_plan_id": plan["id"], "status": "Active"})][:50]
    tpl = db.waivers.find_one({"company_id": cid, "reason": "bk2 race lab", "status": "Approved"})
    return {"base": base, "db": db, "cid": cid, "proj": proj, "books": books, "tpl": tpl,
            "h": {"Authorization": "Bearer " + tok, **BY}, "ms": {"demand": [], "approve": [], "visit": []}, "err": 0}  # fmt: skip


def timed(a, kind, path, body):
    t0 = time.perf_counter()
    r = requests.post(
        a["base"] + "/api" + path, json=body, timeout=120, headers={**a["h"], "Idempotency-Key": uuid.uuid4().hex}
    )
    ms = (time.perf_counter() - t0) * 1000
    if r.status_code < 300:
        a["ms"][kind].append(ms)
    else:
        a["err"] += 1


def one_round(a, i):
    b = a["books"][i % len(a["books"])]
    due = (date.today() + timedelta(days=30)).isoformat()
    timed(
        a,
        "demand",
        "/demands/manual",
        {"booking_id": b["id"], "name": f"BK2 speed {i}", "account_amount": 10, "due_date": due},
    )
    t = a["tpl"]
    w = {k: t[k] for k in ("company_id", "booking_number", "customer_id", "project_id", "block_id", "target",
                           "target_label", "requested_at", "requested_on", "requested_by", "requested_by_name")}  # fmt: skip
    w |= {"id": str(uuid.uuid4()), "waiver_number": f"WV-SP-{uuid.uuid4().hex[:10]}", "booking_id": t["booking_id"],
          "amount_paise": 100, "reason": "bk2 speed", "status": "Pending", "history": []}  # fmt: skip
    a["db"].waivers.insert_one(w)
    timed(a, "approve", f"/waivers/{w['id']}/approve", {})
    d = (date.today() + timedelta(days=30 + i // 60)).isoformat()
    slot = f"{8 + (i % 60) // 6:02d}:{(i % 6) * 10:02d}"
    timed(a, "visit", "/site-visits", {"project_id": a["proj"]["id"], "date": d, "slot_start": slot,
                                       "name": f"BK2 Speed {i}", "phone": f"97{i:08d}"})  # fmt: skip


def p(xs, q):
    xs = sorted(xs)
    return round(xs[int(q * (len(xs) - 1))], 1) if xs else None


def main():
    ap = argparse.ArgumentParser()
    for k in ("a", "adb", "b", "bdb", "who", "out"):
        ap.add_argument("--" + k, required=True)
    ap.add_argument("--rounds", type=int, default=40)
    x = ap.parse_args()
    import os

    from pymongo import MongoClient

    client = MongoClient(os.environ["MONGO_URL"], maxPoolSize=4)
    A, B = arm(x.a, x.adb, x.who, client), arm(x.b, x.bdb, x.who, client)
    for i in range(3):  # warm-up, not measured
        one_round(A, 1000 + i), one_round(B, 1000 + i)
    for a in (A, B):
        a["ms"] = {k: [] for k in a["ms"]}
    for i in range(x.rounds):
        for a in (A, B) if i % 2 == 0 else (B, A):
            one_round(a, i)
    rep = {"rounds": x.rounds}
    for k in ("demand", "approve", "visit"):
        pa, pb = p(A["ms"][k], 0.95), p(B["ms"][k], 0.95)
        rep[k] = {"p50_r7": p(A["ms"][k], 0.5), "p50_bk2": p(B["ms"][k], 0.5), "p95_r7": pa, "p95_bk2": pb,
                  "p95_change_pct": round((pb - pa) / pa * 100, 1) if pa and pb else None,
                  "n": [len(A["ms"][k]), len(B["ms"][k])]}  # fmt: skip
    rep["errors"] = [A["err"], B["err"]]
    Path(x.out).write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep))


if __name__ == "__main__":
    main()
