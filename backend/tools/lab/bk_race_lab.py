"""phase-bk race lab (scratch copies only): Q-213 (gaps), Q-214 (duplicates), Q-215 (double sale), JRN-595/596/597/599.
Two companies at once:
- 10 bursts, each with 20 bookings on 20 different flats + 5 on one contested flat, per company.
- Then 50 concurrent saves on 50 different flats per company.
- Then a refused booking (validation) followed by a valid one.
Afterwards each company's FY booking numbers from its pre-lab last number on must run without a hole or a repeat, and
every flat must have at most one active booking.
python tools/lab/bk_race_lab.py --base http://127.0.0.1:8035 --db kkt_bk_lab --who TS7404:9876574004:582913 \
  --who TS7505:9876575005:582913 --out F.json"""

import argparse
import json
import re
import sys
import threading
import time
from collections import Counter
from datetime import date
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
TAG = "BKR"
BY: dict = {}
FLOORS, PER = 27, 10  # 270 flats per company: 10 × 21 + 50 + spare


def setup(a, db, cid, items):
    plans = {p["code"]: p for p in items(a.call("GET", "/master/payment-plans", page_size=50))}
    plan = plans.get(f"{TAG}1") or a.call("POST", "/master/payment-plans", {
        "name": f"{TAG} 10 % on booking", "code": f"{TAG}1", "installments": [
            {"seq": 1, "name": "On booking", "percent": 10, "trigger_type": "ON_BOOKING", "due_days": 15},
            {"seq": 2, "name": "Possession", "percent": 90, "trigger_type": "ON_DATE", "trigger_date": "2099-01-01",
             "due_days": 15}]})  # fmt: skip
    proj = next((p for p in items(a.call("GET", "/projects")) if p["code"] == f"{TAG}P"), None) or a.call(
        "POST", "/projects", {"name": f"{TAG} Race Heights", "code": f"{TAG}P"}
    )
    if not db.blocks.count_documents({"company_id": cid, "project_id": proj["id"]}):
        ft = items(a.call("GET", "/master/flat-types"))[0]
        bt = items(a.call("GET", "/master/block-types"))[0]
        blk = a.call("POST", "/blocks", {
            "project_id": proj["id"], "block_type_id": bt["id"], "name": f"{TAG} Tower", "code": f"{TAG}T",
            "floors": FLOORS, "flats_per_floor": PER, "floor_start": 1, "numbering_pattern": "{block}-{floor}{pos2}",
            "position_flat_types": [{"position": k, "flat_type_id": ft["id"]} for k in range(1, PER + 1)],
            "rate_per_sqft": 5000})  # fmt: skip
        a.call("POST", "/payment-plan-assignments", {"payment_plan_id": plan["id"], "project_id": proj["id"],
                                                     "block_id": blk["id"], "is_default": True})  # fmt: skip
    flats = []
    for page in range(1, 5):
        got = items(a.call("GET", "/flats", project_id=proj["id"], page_size=100, page=page))
        flats += got
        if len(got) < 100:
            break
    for f in flats:
        if f.get("status") == "Available" and not f.get("cost_ready"):
            if not f.get("saleable_sqft"):
                a.call("PATCH", f"/flats/{f['id']}/pricing", {"saleable_sqft": 1000, "pricing_mode": "rate",
                                                             "rate_per_sqft": 5000, "version": f["version"]})  # fmt: skip
            cur = a.call("GET", f"/flat-cost/{f['id']}") or {}
            a.call(
                "PUT",
                f"/flat-cost/{f['id']}",
                {"flat": {"mode": "per_sqft", "rate": 5000}, "version": cur.get("version")},
            )
    free = [f for f in items(a.call("GET", "/flats", project_id=proj["id"], status="Available", page_size=100))]
    for page in range(2, 5):
        got = items(a.call("GET", "/flats", project_id=proj["id"], status="Available", page_size=100, page=page))
        free += got
        if len(got) < 100:
            break
    return plan, [f for f in free if f.get("status") == "Available"]


def numbers(db, cid, fy):
    out = []
    for b in db.bookings.find({"company_id": cid, "booking_number": {"$regex": f"-{fy}-"}}, {"booking_number": 1}):
        m = re.search(r"(\d+)$", b["booking_number"])
        out.append(int(m.group(1)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--who", action="append", required=True)
    ap.add_argument("--bursts", type=int, default=10)
    ap.add_argument("--also", action="append", default=[], help="more server copies on the same DB: saves alternate")
    ap.add_argument("--out", required=True)
    a_ = ap.parse_args()
    from tools._env import bind_db

    bind_db(a_.db)
    import os

    from pymongo import MongoClient

    from tools.lab import mc3_seed
    from tools.lab.mc3_seed import Api, items

    sess = requests.Session()  # one pool: thousands of calls without running out of local ports
    sess.mount("http://", requests.adapters.HTTPAdapter(pool_connections=4, pool_maxsize=200))
    mc3_seed.requests = sess
    globals()["requests"] = sess

    db = MongoClient(os.environ["MONGO_URL"], maxPoolSize=4)[a_.db]
    fy = "2627"
    BY.update({"x-rate-limit-bypass": os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN") or "kkt-test-bypass-local"})
    co = {}
    for w in a_.who:
        code, ph, pin = w.split(":")
        r = requests.post(a_.base + "/api/auth/staff/login", json={"code": code, "phone": ph, "pin": pin}, timeout=60)
        tok = r.json()["access_token"]
        api = Api(a_.base, tok)
        cid = db.companies.find_one({"company_code": code})["id"]
        plan, free = setup(api, db, cid, items)
        custs = items(api.call("GET", "/customers", page_size=50))
        before = numbers(db, cid, fy)
        co[code] = {"api": api, "tok": tok, "cid": cid, "plan": plan, "free": free, "custs": custs,
                    "last_before": max(before or [0]), "count_before": len(before)}  # fmt: skip
        print(code, "free flats", len(free), "last number before", co[code]["last_before"], flush=True)
    need = a_.bursts * 21 + 50 + 2
    assert all(len(c["free"]) >= need for c in co.values()), {k: len(c["free"]) for k, c in co.items()}

    results = []
    lock = threading.Lock()

    def book(code, flat, i, body_extra=None):
        c = co[code]
        body = {"flat_id": flat["id"], "customer_id": c["custs"][i % len(c["custs"])]["id"],
                "payment_plan_id": c["plan"]["id"], "booking_date": date.today().isoformat(),
                "price": {"discount_mode": "total", "discount_total": 0, "p5": 0, "cash_in_agreement": "ignore"}}  # fmt: skip
        body |= body_extra or {}
        t0 = time.perf_counter()
        bases = [a_.base] + a_.also
        r = requests.post(bases[i % len(bases)] + "/api/bookings", json=body, timeout=180,
                          headers={"Authorization": "Bearer " + c["tok"], "Idempotency-Key": f"{code}-{flat['id']}-{i}-{time.time_ns()}", **BY})  # fmt: skip
        row = {"code": code, "flat": flat["id"], "status": r.status_code, "ms": round((time.perf_counter() - t0) * 1000),
               "number": (r.json() or {}).get("booking_number") if r.status_code == 201 else None,
               "err": (r.json() or {}).get("code") if r.status_code >= 400 and "json" in r.headers.get("content-type", "") else None}  # fmt: skip
        with lock:
            results.append(row)

    def burst(jobs):
        ts = [threading.Thread(target=book, args=j) for j in jobs]
        [t.start() for t in ts]
        [t.join() for t in ts]

    bursts = []
    for k in range(a_.bursts):
        jobs = []
        for code, c in co.items():
            flats, c["free"] = c["free"][:21], c["free"][21:]
            jobs += [(code, f, i) for i, f in enumerate(flats[:20])] + [(code, flats[20], 100 + i) for i in range(5)]
        n0 = len(results)
        burst(jobs)
        got = results[n0:]
        bursts.append({c: dict(Counter(r["status"] for r in got if r["code"] == c)) for c in co})
        print("burst", k + 1, bursts[-1], flush=True)
    n0 = len(results)
    jobs = []
    for code, c in co.items():
        flats, c["free"] = c["free"][:50], c["free"][50:]
        jobs += [(code, f, i) for i, f in enumerate(flats)]
    burst(jobs)
    fifty = {c: dict(Counter(r["status"] for r in results[n0:] if r["code"] == c)) for c in co}
    print("50 at once", fifty, flush=True)
    refused = {}
    for code, c in co.items():  # JRN-597: a refused booking, then a valid one gets the very next number
        f1 = c["free"][0]
        last = max(numbers(db, c["cid"], fy))
        r1 = requests.post(a_.base + "/api/bookings", timeout=60, headers={"Authorization": "Bearer " + c["tok"], **BY},
                           json={"flat_id": f1["id"], "customer_id": c["custs"][0]["id"], "payment_plan_id": c["plan"]["id"],
                                 "booking_date": date.today().isoformat()})  # no price card → 422  # fmt: skip
        n_before = len(results)
        book(code, f1, 7)
        refused[code] = {"refused": r1.status_code, "valid": results[n_before]["status"],
                         "number": results[n_before]["number"], "expected_seq": last + 1}  # fmt: skip
    rep = {"bursts": bursts, "fifty": fifty, "refused_then_valid": refused, "companies": {}}
    ok = True
    for code, c in co.items():
        ns = numbers(db, c["cid"], fy)
        new = sorted(n for n in ns if n > c["last_before"])
        mine = [r for r in results if r["code"] == code]
        saved = [r for r in mine if r["status"] == 201]
        dup = [n for n, k in Counter(ns).items() if k > 1]
        holes = sorted(set(range(c["last_before"] + 1, (max(new) if new else c["last_before"]) + 1)) - set(new))
        flats_active = Counter(
            b["flat_id"] for b in db.bookings.find({"company_id": c["cid"], "status": "Active"}, {"flat_id": 1})
        )
        double = [f for f, k in flats_active.items() if k > 1]
        other = Counter((r["status"], r["err"]) for r in mine if r["status"] != 201)
        lat = sorted(r["ms"] for r in saved)
        exp_saved = a_.bursts * 21 + 50 + 1
        rc = refused[code]
        cr = {"saved": len(saved), "expected_saved": exp_saved, "new_numbers": len(new), "gaps": holes[:20], "n_gaps": len(holes),
              "duplicates": dup, "double_sold_flats": double, "refusals": {f"{s} {e}": k for (s, e), k in other.items()},
              "first_new": new[0] if new else None, "last_new": new[-1] if new else None, "p95_ms_under_race": lat[int(0.95 * (len(lat) - 1))] if lat else None,
              "refused_then_valid_ok": rc["refused"] == 422 and rc["valid"] == 201 and rc["number"].endswith(f"{rc['expected_seq']:04d}")}  # fmt: skip
        cr["PASS"] = (not holes and not dup and not double and len(saved) == exp_saved == len(new) and cr["refused_then_valid_ok"]
                      and set(other) <= {(409, "FLAT_NOT_AVAILABLE")})  # fmt: skip
        ok &= cr["PASS"]
        rep["companies"][code] = cr
    rep["PASS"] = ok
    Path(a_.out).write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep["companies"], indent=1))
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
