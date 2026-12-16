"""phase-bk2 race lab (scratch copies only): Q-229 gaps, Q-230 duplicates, Q-231 correctness; JRN-624…628.
Two companies at once, per series:
- demand: 10 bursts; each runs 5 dues raises at once over the same 50 bookings (every pending instalment is raised by
  5 racers) → 50 different instalments, each contested 5 ×; then the bulk path (stage completion) racing 4 raises.
- credit note: 10 bursts; each has 5 approvals + 1 rejection racing on one waiver, beside 10 normal approvals; then
  50 approvals at once.
- site visit: 10 bursts; each has 5 bookings racing for a 1-place slot, beside 20 open slots; then 50 at once.
Afterwards each company's FY numbers from its pre-lab last number on must run without a hole or a repeat.
python tools/lab/bk2_race_lab.py --base http://127.0.0.1:8045 --db kkt_bk2_race --who TS7101:9876571001:582913 \
  --who TS7202:9876572002:582913 --out F.json"""

import argparse
import json
import re
import sys
import threading
import time
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
TAG = "BK2"
FY = "2627"
BY: dict = {}
N_BOOK = 50
DUE_DAYS = [f"2027-01-{d:02d}" for d in range(2, 12)]  # 10 ON_DATE instalments, one per burst
SERIES = {"demand": ("demands", "demand_number"), "credit_note": ("waivers", "cn_number"),
          "visit": ("site_visits", "visit_number")}  # fmt: skip


def nums(db, cid, coll, field):
    out = []
    for d in db[coll].find({"company_id": cid, field: {"$regex": f"-{FY}-"}}, {field: 1}):
        out.append(int(re.search(r"(\d+)$", d[field]).group(1)))
    return out


def setup(a, db, cid, items, lab):
    lab.TAG = TAG
    _, free = lab.setup(a, db, cid, items)
    proj = next(p for p in items(a.call("GET", "/projects")) if p["code"] == f"{TAG}P")
    blk = db.blocks.find_one({"company_id": cid, "project_id": proj["id"]})
    a.call("GET", f"/blocks/{blk['id']}/construction")  # the tower's stage list is made on first read
    blk = db.blocks.find_one({"id": blk["id"]})
    if len(blk.get("construction_stages") or []) < 2:  # a second stage after the booking one, for the bulk raise
        ms = {m["code"]: m for m in items(a.call("GET", "/master/construction-stages", page_size=100))}
        slab = ms.get(f"{TAG}S") or a.call(
            "POST", "/master/construction-stages", {"name": f"{TAG} Slab", "code": f"{TAG}S"}
        )
        seq = [{"stage_id": blk["construction_stages"][0]["stage_id"], "seq": 1}, {"stage_id": slab["id"], "seq": 2}]
        a.call("PATCH", f"/blocks/{blk['id']}/stage-sequence", {"construction_stage_sequence": seq})
        blk = db.blocks.find_one({"id": blk["id"]})
    stage = blk["construction_stages"][1]["stage_id"]  # not the booking stage
    plans = {p["code"]: p for p in items(a.call("GET", "/master/payment-plans", page_size=50))}
    inst = [{"seq": 1, "name": "On booking", "percent": 10, "trigger_type": "ON_BOOKING", "due_days": 15}]
    inst += [{"seq": i + 2, "name": f"Date {d}", "percent": 5, "trigger_type": "ON_DATE", "trigger_date": d, "due_days": 15}
             for i, d in enumerate(DUE_DAYS)]  # fmt: skip
    inst += [{"seq": 12, "name": "Stage", "percent": 5, "trigger_type": "ON_STAGE", "trigger_stage_id": stage, "due_days": 15},
             {"seq": 13, "name": "Possession", "percent": 35, "trigger_type": "ON_DATE", "trigger_date": "2099-01-01", "due_days": 15}]  # fmt: skip
    plan = plans.get(f"{TAG}D") or a.call("POST", "/master/payment-plans", {"name": f"{TAG} dues race", "code": f"{TAG}D",
                                                                           "installments": inst})  # fmt: skip
    a.call("POST", "/payment-plan-assignments", {"payment_plan_id": plan["id"], "project_id": proj["id"],
                                                 "block_id": blk["id"], "is_default": False})  # fmt: skip
    vis = {"enabled": True, "capacity_per_slot": 1, "slot_minutes": 10, "start_time": "08:00", "end_time": "20:00",
           "min_lead_hours": 0, "max_days_ahead": 60, "visit_days": list(range(7)), "blackout_dates": []}  # fmt: skip
    db.projects.update_one({"id": proj["id"]}, {"$set": {"website.site_visits": vis}})  # lab DB only
    return plan, proj, blk, stage, free


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--who", action="append", required=True)
    ap.add_argument("--bursts", type=int, default=10)
    ap.add_argument("--also", action="append", default=[], help="more server processes on the same DB: calls alternate")
    ap.add_argument("--out", required=True)
    a_ = ap.parse_args()
    from tools._env import bind_db

    bind_db(a_.db)
    import os

    from pymongo import MongoClient

    from tools.lab import bk_race_lab as lab
    from tools.lab import mc3_seed
    from tools.lab.mc3_seed import Api, items

    sess = requests.Session()
    sess.mount("http://", requests.adapters.HTTPAdapter(pool_connections=4, pool_maxsize=200))
    mc3_seed.requests = sess
    globals()["requests"] = sess
    db = MongoClient(os.environ["MONGO_URL"], maxPoolSize=4)[a_.db]
    BY.update({"x-rate-limit-bypass": os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN") or "kkt-test-bypass-local"})
    results, lock = [], threading.Lock()

    def call(code, kind, method, path, body=None, params=None):
        c = co[code]
        bases = [a_.base] + a_.also
        with lock:
            c["n"] = c.get("n", 0) + 1
        t0 = time.perf_counter()
        r = requests.request(method, bases[c["n"] % len(bases)] + "/api" + path, json=body, params=params, timeout=300,
                             headers={"Authorization": "Bearer " + c["tok"], "Idempotency-Key": f"{code}-{time.time_ns()}", **BY})  # fmt: skip
        js = r.json() if "json" in r.headers.get("content-type", "") else {}
        row = {"code": code, "kind": kind, "status": r.status_code, "ms": round((time.perf_counter() - t0) * 1000),
               "err": js.get("code") if r.status_code >= 400 and isinstance(js, dict) else None}  # fmt: skip
        with lock:
            results.append(row)
        return r.status_code, js

    def burst(jobs):
        ts = [threading.Thread(target=call, args=j) for j in jobs]
        [t.start() for t in ts]
        [t.join() for t in ts]

    co = {}
    for w in a_.who:
        code, ph, pin = w.split(":")
        r = requests.post(a_.base + "/api/auth/staff/login", json={"code": code, "phone": ph, "pin": pin}, timeout=60)
        tok = r.json()["access_token"]
        api = Api(a_.base, tok)
        cid = db.companies.find_one({"company_code": code})["id"]
        plan, proj, blk, stage, free = setup(api, db, cid, items, lab)
        co[code] = {"tok": tok, "api": api, "cid": cid, "plan": plan, "proj": proj, "blk": blk, "stage": stage}
        custs = items(api.call("GET", "/customers", page_size=50))
        books = list(
            db.bookings.find({"company_id": cid, "payment_plan_id": plan["id"], "status": "Active"}, {"id": 1})
        )
        for i, f in enumerate(free[: max(0, N_BOOK - len(books))]):
            api.call("POST", "/bookings", {"flat_id": f["id"], "customer_id": custs[i % len(custs)]["id"],
                                           "payment_plan_id": plan["id"], "booking_date": date.today().isoformat(),
                                           "price": {"discount_mode": "total", "discount_total": 0, "p5": 0,
                                                     "cash_in_agreement": "ignore"}})  # fmt: skip
        co[code]["books"] = [b["id"] for b in db.bookings.find({"company_id": cid, "payment_plan_id": plan["id"],
                                                                 "status": "Active"}, {"id": 1})][:N_BOOK]  # fmt: skip
        co[code]["before"] = {s: max(nums(db, cid, *SERIES[s]) or [0]) for s in SERIES}  # fmt: skip
        print(code, "bookings", len(co[code]["books"]), "last before", co[code]["before"], flush=True)

    import uuid

    def waiver(code, bid):
        """A pending waiver request. An owner's own request is approved at once (REQ-251), so the lab copies the shape of
        the company's real request (services.waivers.new_request) as a pending one, straight into the lab DB."""
        c = co[code]
        b = db.bookings.find_one({"id": bid})
        w = {"id": str(uuid.uuid4()), "company_id": c["cid"], "waiver_number": f"WV-LAB-{uuid.uuid4().hex[:10]}",
             "booking_id": bid, "booking_number": b["booking_number"], "customer_id": b["customer_id"],
             "customer_name": b.get("customer_name"), "project_id": b["project_id"], "block_id": b.get("block_id"),
             "target": c["target"], "target_label": c["target"].get("label"), "amount_paise": 10000,
             "reason": "bk2 race lab", "note": None, "status": "Pending", "requested_at": c["tpl"]["requested_at"],
             "requested_on": c["tpl"]["requested_on"], "requested_by": c["tpl"]["requested_by"],
             "requested_by_name": c["tpl"]["requested_by_name"], "history": []}  # fmt: skip
        db.waivers.insert_one(w)
        return w["id"]

    for code, c in co.items():  # the template: one real request (approved at once, with its credit note)
        st, js = call(code, "waiver.request", "POST", "/waivers", {"booking_id": c["books"][0], "amount": 100,
                      "target": {"kind": "share", "share": "Account"}, "reason": "bk2 race lab"})  # fmt: skip
        assert st == 201, (st, js)
        c["tpl"] = db.waivers.find_one({"id": js["id"]})
        c["target"] = c["tpl"]["target"]

    rep = {"demand": [], "credit_note": [], "visit": []}
    # demand: every burst = 5 dues raises at once per company, each over the same 50 pending instalments
    for k in range(a_.bursts):
        n0 = len(results)
        burst(
            [
                (code, "demand.raise", "POST", "/admin/run-dues", None, {"as_of": DUE_DAYS[k]})
                for code in co
                for _ in range(5)
            ]
        )
        rep["demand"].append({c: dict(Counter(r["status"] for r in results[n0:] if r["code"] == c)) for c in co})
        print("demand burst", k + 1, rep["demand"][-1], flush=True)
    today = date.today().isoformat()
    jobs = []
    for code, c in co.items():  # bulk path (stage completion) racing 4 single raises of the same instalment
        jobs.append((code, "demand.stage", "POST", f"/blocks/{c['blk']['id']}/construction/stage",
                     {"stage_id": c["stage"], "completed_on": today}))  # fmt: skip
        jobs += [(code, "demand.raise", "POST", "/admin/run-dues", None, {"as_of": DUE_DAYS[-1]}) for _ in range(4)]
    n0 = len(results)
    burst(jobs)
    rep["demand_bulk"] = {c: Counter(f"{r['kind']} {r['status']}" for r in results[n0:] if r["code"] == c) for c in co}
    print("demand bulk", rep["demand_bulk"], flush=True)
    # credit note
    for k in range(a_.bursts):
        jobs = []
        for code, c in co.items():
            normal = [waiver(code, b) for b in c["books"][:10]]
            hot = waiver(code, c["books"][10 + k])
            jobs += [(code, "cn.approve", "POST", f"/waivers/{w}/approve") for w in normal]
            jobs += [(code, "cn.race", "POST", f"/waivers/{hot}/approve") for _ in range(5)]
            jobs.append((code, "cn.reject", "POST", f"/waivers/{hot}/reject", {"reason": "bk2 race lab reject"}))
        n0 = len(results)
        burst(jobs)
        rep["credit_note"].append(
            {c: dict(Counter(f"{r['kind']} {r['status']}" for r in results[n0:] if r["code"] == c)) for c in co}
        )
        print("cn burst", k + 1, rep["credit_note"][-1], flush=True)
    jobs = []
    for code, c in co.items():
        jobs += [(code, "cn.approve", "POST", f"/waivers/{waiver(code, b)}/approve") for b in c["books"][:50]]
    n0 = len(results)
    burst(jobs)
    rep["credit_note_50"] = {c: dict(Counter(r["status"] for r in results[n0:] if r["code"] == c)) for c in co}
    print("cn 50", rep["credit_note_50"], flush=True)
    # site visits: day k, slot 0 contested by 5, slots 1…20 open; then 50 at once over 2 more days
    slots = [f"{8 + m // 6:02d}:{(m % 6) * 10:02d}" for m in range(72)]

    def visit(code, d, s, i):
        return (code, "visit", "POST", "/site-visits", {"project_id": co[code]["proj"]["id"], "date": d, "slot_start": s,
                                                   "name": f"BK2 Visitor {i}", "phone": f"98{i % 10}00{i:05d}"[:10]})  # fmt: skip

    base = date.today() + timedelta(days=2)
    for k in range(a_.bursts):
        d = (base + timedelta(days=k)).isoformat()
        jobs = []
        for code in co:
            jobs += [visit(code, d, slots[0], 100 + j) for j in range(5)] + [
                visit(code, d, slots[j], j) for j in range(1, 21)
            ]
        n0 = len(results)
        burst(jobs)
        rep["visit"].append(
            {c: dict(Counter((r["status"], r["err"]) for r in results[n0:] if r["code"] == c)) for c in co}
        )
        print(
            "visit burst",
            k + 1,
            {c: {str(x): n for x, n in v.items()} for c, v in rep["visit"][-1].items()},
            flush=True,
        )
    jobs = []
    for code in co:
        for j in range(50):
            jobs.append(visit(code, (base + timedelta(days=a_.bursts + j // 25)).isoformat(), slots[j % 25], 500 + j))
    n0 = len(results)
    burst(jobs)
    rep["visit_50"] = {c: dict(Counter(r["status"] for r in results[n0:] if r["code"] == c)) for c in co}
    for v in rep["visit"]:
        for c in v:
            v[c] = {f"{s} {e}": n for (s, e), n in v[c].items()}
    # checks
    ok = True
    rep["companies"] = {}
    for code, c in co.items():
        cid, out = c["cid"], {}
        for s, (coll, field) in SERIES.items():
            ns = nums(db, cid, coll, field)
            new = sorted(n for n in ns if n > c["before"][s])
            dup = [n for n, k in Counter(ns).items() if k > 1]
            holes = sorted(set(range(c["before"][s] + 1, (new[-1] if new else c["before"][s]) + 1)) - set(new))
            out[s] = {"new": len(new), "first": new[0] if new else None, "last": new[-1] if new else None,
                      "n_gaps": len(holes), "gaps": holes[:20], "duplicates": dup[:20]}  # fmt: skip
        per_inst = Counter((d["booking_id"], d.get("installment_seq")) for d in db.demands.find(
            {"company_id": cid, "booking_id": {"$in": c["books"]}, "voided": {"$ne": True}}, {"booking_id": 1, "installment_seq": 1}))  # fmt: skip
        want = {(b, s) for b in c["books"] for s in range(2, 2 + a_.bursts)} | {(b, 12) for b in c["books"]}
        out["demand"]["instalments_not_exactly_one"] = sum(1 for x in want if per_inst.get(x) != 1) + sum(
            1 for x, k in per_inst.items() if k > 1
        )
        ws = list(
            db.waivers.find({"company_id": cid, "reason": {"$regex": "^bk2 race lab"}}, {"status": 1, "cn_number": 1})
        )
        out["credit_note"]["approved"] = sum(1 for w in ws if w["status"] == "Approved")
        out["credit_note"]["waivers_wrong_cn"] = sum(
            1 for w in ws if (w["status"] == "Approved") != bool(w.get("cn_number"))
        )
        out["credit_note"]["cn_vs_approved_ok"] = out["credit_note"]["new"] == out["credit_note"]["approved"]
        occ = Counter((v["date"], v["slot_start"]) for v in db.site_visits.find(
            {"company_id": cid, "project_id": c["proj"]["id"], "status": {"$ne": "Cancelled"}}, {"date": 1, "slot_start": 1}))  # fmt: skip
        out["visit"]["slots_over_capacity"] = sum(1 for k in occ.values() if k > 1)
        out["visit"]["unnumbered"] = db.site_visits.count_documents(
            {"company_id": cid, "visit_number": {"$exists": False}}
        )
        lat = {k: sorted(r["ms"] for r in results if r["code"] == code and r["kind"] == k and r["status"] < 300)
               for k in ("demand.raise", "cn.approve", "visit")}  # fmt: skip
        out["p95_ms_under_race"] = {k: v[int(0.95 * (len(v) - 1))] if v else None for k, v in lat.items()}
        out["5xx"] = sum(1 for r in results if r["code"] == code and r["status"] >= 500)
        out["PASS"] = (all(not out[s]["n_gaps"] and not out[s]["duplicates"] for s in SERIES) and not out["5xx"]
                       and not out["demand"]["instalments_not_exactly_one"] and not out["credit_note"]["waivers_wrong_cn"]
                       and out["credit_note"]["cn_vs_approved_ok"] and not out["visit"]["slots_over_capacity"]
                       and not out["visit"]["unnumbered"])  # fmt: skip
        ok &= out["PASS"]
        rep["companies"][code] = out
    rep["PASS"] = ok
    Path(a_.out).write_text(json.dumps(rep, indent=1, default=str))
    print(json.dumps(rep["companies"], indent=1))
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
