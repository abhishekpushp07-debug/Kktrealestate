"""A4 Q-153 tie-out (lab, read-only): PRJ vs FIN-1 / FIN-5 / project-statement / construction-vs-plan / stage-bills /
plan-position over the tie-out matrix (admin = P5 view, accounts.ao = Account-only view; all, each project, each tower).
Paisa differences must be 0. Usage: a4_tieout.py BASE"""

import os
import sys
from collections import defaultdict

import requests
from pymongo import MongoClient

API = sys.argv[1].rstrip("/") + "/api"
PW = os.environ["DEMO_PASSWORD"]
FAILS, N = [], [0]


def H(email):
    t = requests.post(f"{API}/auth/login", json={"email": email, "password": PW}).json().get("access_token")
    return {"Authorization": f"Bearer {t}"} if t else None


def pw(h, sec, code, f):
    r = requests.post(f"{API}/powerful/{sec}/{code}", json={"filters": f}, headers=h, timeout=120)
    assert r.status_code == 200, (code, r.status_code, r.text[:200])
    return r.json()


def eq(name, a, b):
    N[0] += 1
    if a != b:
        FAILS.append(f"{name}: {a} vs {b} (Δ {a - b if isinstance(a, int) and isinstance(b, int) else '—'})")


def classic(h, path, **q):
    return requests.get(f"{API}{path}", params=q, headers=h, timeout=120).json()


def run(who, h, f, label, may):
    p1, p2, p3, p4 = (pw(h, "prj", f"PRJ-{i}", f) if f"PRJ-{i}" in may else None for i in (1, 2, 3, 4))
    for r in (p2, p3):
        if r:
            eq(f"{who} {label} {r['code']} own ties", r["ties_ok"], True)
    if not p1 or "FIN-1" not in may:
        return p1, p2, p3
    f1 = pw(h, "fin", "FIN-1", f)["totals"]
    eq(f"{who} {label} PRJ-1 ₹ sold = FIN-1 deal", p1["totals"]["value_sold"], f1["deal"])
    eq(f"{who} {label} PRJ-1 due = FIN-1 due", p1["totals"]["due"], f1["due"])
    eq(f"{who} {label} PRJ-1 received = FIN-1 received", p1["totals"]["received"], f1["received"])
    eq(f"{who} {label} PRJ-4 ₹ sold = FIN-1 deal", p4["totals"]["value_sold"], f1["deal"])
    eq(f"{who} {label} PRJ-4 due = FIN-1 due", p4["totals"]["due"], f1["due"])
    for r in (p1, p4):
        eq(f"{who} {label} {r['code']} own ties", r["ties_ok"], True)
    return p1, p2, p3


def cancelled_stage_bills(towers):
    """Read-only reconciling item: the classic report counts live (non-voided) stage bills of every booking, PRJ-2
    only live bookings, so bills of Cancelled bookings that were not voided at cancellation are named separately."""
    db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    gone = {b["id"] for b in db.bookings.find({"block_id": {"$in": towers}, "status": "Cancelled"}, {"id": 1})}
    out = defaultdict(int)
    for t in towers:
        done = {
            x["stage_id"]
            for x in db.blocks.find_one({"id": t}).get("construction_stages") or []
            if x.get("status") == "Completed"
        }
        for d in db.demands.find({"block_id": t, "booking_id": {"$in": list(gone)}, "voided": {"$ne": True},
                                  "trigger_type": {"$in": ["ON_STAGE", "ON_POSSESSION"]}}):  # fmt: skip
            out[t] += d["total_demand_paise"] if d.get("trigger_stage_id") in done else 0
    return out


def stage_classic(h, towers):
    """Construction-vs-plan Σ demanded per tower (completed stages) — the classic stage bills."""
    out, exp = defaultdict(int), {}
    for t in towers:
        d = classic(h, "/reports/construction-vs-plan", block_id=t)
        exp[t] = d["totals"]["expected_paise"]
        for r in d["rows"]:
            if r["status"] == "Completed":
                out[t] += r["demanded_paise"]
    return out, exp


def main():
    adm, ao = H("admin@kkt.in"), H("accounts.ao@kkt.in")
    meta = requests.get(f"{API}/powerful/meta", headers=adm).json()
    for who, h in (("admin", adm), ("accounts.ao", ao)):
        if h is None:
            print(who, "has no login on this database — skipped")
            continue
        m = requests.get(f"{API}/powerful/meta", headers=h).json()
        may = {r["code"] for sec in m["sections"] for r in sec["reports"]}
        print(who, "may open", sorted(x for x in may if x[:3] in ("PRJ", "FIN")))
        _, p2, p3 = run(who, h, {}, "all", may)
        for p in meta["projects"]:
            run(who, h, {"projects": [p["id"]]}, p["name"], may)
        if not p2 or not p3:
            continue
        towers = [t["tower_id"] for t in p2["towers"]]
        if who == "admin":  # the classic stage reports are P5-view reports (total demands)
            cl, cexp = stage_classic(h, towers)
            for t in p3["timeline"]:
                eq(f"{who} PRJ-3 {t['tower']} pending ₹ (engine) = construction-vs-plan expected",
                   sum(s["amount"] for s in t["stages"]), cexp[t["tower_id"]])  # fmt: skip
            gone = cancelled_stage_bills(towers)
            for t in p2["towers"]:
                eq(f"{who} PRJ-2 {t['tower']} billed (engine) + cancelled bookings' unvoided bills = construction-vs-plan",
                   sum(s["billed"] for s in p2["stages"] if s["tower_id"] == t["tower_id"]) + gone[t["tower_id"]],
                   cl[t["tower_id"]])  # fmt: skip
            print("reconciling item (cancelled bookings' unvoided stage bills):",
                  {t["tower"]: gone[t["tower_id"]] for t in p2["towers"] if gone[t["tower_id"]]})  # fmt: skip
            f5 = pw(h, "fin", "FIN-5", {})
            eq(f"{who} PRJ-3 pending stage ₹ ≤ FIN-5 expected (FIN-5 adds date/other triggers)",
               p3["totals"]["pending"] <= f5["totals"].get("expected", 0), True)  # fmt: skip
    print(f"{N[0] - len(FAILS)}/{N[0]} ties hold")
    for x in FAILS:
        print("FAIL", x)
    sys.exit(1 if FAILS else 0)


main()
