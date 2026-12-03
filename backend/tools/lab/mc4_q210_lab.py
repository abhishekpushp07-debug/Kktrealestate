"""MC4 Q-210 lab (scratch DBs only): ≥ 20 bookings per option for a Standard English company through the API —
varied Account / Cash splits incl. cash 0, odd amounts and GST rates (rounding), a 30 % booking stage so the 10 %
pre-agreement cap binds (the edge on both sides), cash edited after booking, a cancellation and a refund, cash receipts
up to and over the band limit, and an Account-only user's view. Checks each booking as it goes.

python tools/lab/mc4_q210_lab.py --base http://localhost:8031 --db kkt_wt_src --who TS7303:9876573003:582913 --out /tmp/q210.json"""

import argparse
import json
import random
import sys
from datetime import date
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.lab.mc3_seed import ERRORS, Api, _device, items  # noqa: E402

SHARES = [0, 0, 0.02, 0.05, 0.08, 0.1, 0.13, 0.17, 0.2, 0.25, 0.3, 0.33, 0.37, 0.4, 0.45, 0.5, 0.55, 0.6, 0.66, 0.7,
          0.75, 0.8]  # fmt: skip
GST = [None, 1, 5, 12, 18]
TAG = "MC4Q"


def setup(a, db, cid):
    plans = {p["code"]: p for p in items(a.call("GET", "/master/payment-plans", page_size=50))}
    plan = plans.get(f"{TAG}30") or a.call("POST", "/master/payment-plans", {
        "name": f"{TAG} 30 % on booking", "code": f"{TAG}30", "installments": [
            {"seq": 1, "name": "On booking", "percent": 30, "trigger_type": "ON_BOOKING", "due_days": 15},
            {"seq": 2, "name": "Possession", "percent": 70, "trigger_type": "ON_DATE", "trigger_date": "2099-01-01",
             "due_days": 15}]})  # fmt: skip
    proj = next((p for p in items(a.call("GET", "/projects")) if p["code"] == f"{TAG}P"), None) or a.call(
        "POST", "/projects", {"name": f"{TAG} Money Heights", "code": f"{TAG}P"}
    )
    if not db.blocks.count_documents({"company_id": cid, "project_id": proj["id"]}):
        ft = items(a.call("GET", "/master/flat-types"))[0]
        bt = items(a.call("GET", "/master/block-types"))[0]
        blk = a.call("POST", "/blocks", {
            "project_id": proj["id"], "block_type_id": bt["id"], "name": f"{TAG} Tower", "code": f"{TAG}T",
            "floors": 10, "flats_per_floor": 5, "floor_start": 1, "numbering_pattern": "{block}-{floor}{pos2}",
            "position_flat_types": [{"position": k, "flat_type_id": ft["id"]} for k in range(1, 6)],
            "rate_per_sqft": 4321})  # fmt: skip
        a.call("POST", "/payment-plan-assignments", {"payment_plan_id": plan["id"], "project_id": proj["id"],
                                                     "block_id": blk["id"], "is_default": True})  # fmt: skip
        for i, f in enumerate(items(a.call("GET", "/flats", block_id=blk["id"], page_size=100))):
            a.call("PATCH", f"/flats/{f['id']}/pricing", {"saleable_sqft": 937 + 13 * i, "pricing_mode": "rate",
                                                         "rate_per_sqft": 4321 + 7 * i, "version": f["version"]})  # fmt: skip
    for i, f in enumerate(items(a.call("GET", "/flats", project_id=proj["id"], page_size=100))):
        cur = a.call("GET", f"/flat-cost/{f['id']}") or {}
        if f.get("status") == "Available" and not cur.get("ready"):
            a.call("PUT", f"/flat-cost/{f['id']}", {"flat": {"mode": "per_sqft", "rate": 4321 + 7 * i},
                                                   "version": cur.get("version")})  # fmt: skip
    return plan, proj


def account_only_user(a, db, cid, code):
    roles = {r["name"]: r for r in items(a.call("GET", "/roles"))}
    name = f"{TAG} Account desk"
    if name not in roles:
        a.call("POST", "/roles", {"name": name, "permissions": [
            "sales.booking.view", "sales.customer.view", "finance.payment.view", "reports.sales_team.view", "admin.history.view"]})  # fmt: skip
        roles = {r["name"]: r for r in items(a.call("GET", "/roles"))}
    ph, pin = f"98{int(code[-4:]):04d}0099", "605918"
    if not db.users.find_one({"company_id": cid, "pin_phone": ph}):
        requests.post(a.base + "/auth/staff/request", timeout=60, headers=_device(), json={
            "code": code, "name": f"tscheck {TAG} Account desk", "phone": ph, "pin": pin, "confirm_pin": pin})  # fmt: skip
        req = next((r for r in items(a.call("GET", "/staff/requests", status="pending")) if r["phone"] == ph), None)
        a.call("POST", f"/staff/requests/{req['id']}/approve", {"role_id": roles[name]["id"]})
    r = requests.post(a.base + "/auth/staff/login", timeout=60, headers=_device(),
                      json={"code": code, "phone": ph, "pin": pin})  # fmt: skip
    return Api(a.base.removesuffix("/api"), r.json()["access_token"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://localhost:8001")
    ap.add_argument("--db", required=True)
    ap.add_argument("--who", required=True)
    ap.add_argument("--per-option", type=int, default=20)
    ap.add_argument("--out", required=True)
    x = ap.parse_args()
    from tools._env import bind_db

    bind_db(x.db)
    import os

    from pymongo import MongoClient

    from services import billing_rule as BR
    from services import cash_in_agreement as CIA

    db = MongoClient(os.environ["MONGO_URL"])[x.db]
    code, phone, pin = x.who.split(":")
    r = requests.post(f"{x.base}/api/auth/staff/login", json={"code": code, "phone": phone, "pin": pin}, timeout=60)
    a = Api(x.base, r.json()["access_token"])
    cid = db.companies.find_one({"company_code": code})["id"]
    random.seed(4210)
    plan, proj = setup(a, db, cid)
    custs = items(a.call("GET", "/customers", page_size=50))
    modes = {m["code"]: m for m in items(a.call("GET", "/master/payment-modes"))}
    rep = {"bookings": [], "checks": [], "errors": ERRORS}

    def check(name, ok, **kw):
        rep["checks"].append({"check": name, "ok": bool(ok), **kw})

    free = [
        f
        for f in items(a.call("GET", "/flats", project_id=proj["id"], page_size=100))
        if f.get("status") == "Available"
    ]
    made = db.bookings.count_documents({"company_id": cid, "project_id": proj["id"], "status": "Active"})
    for i, f in enumerate(free[: max(0, 2 * x.per_option + 4 - made)]):  # + 4: cash-0 "Include" stores Not included
        choice = ("include", "ignore")[i % 2]
        share = SHARES[(i // 2) % len(SHARES)]
        prev = a.call("POST", f"/flat-cost/{f['id']}/price", {"discount_mode": "total", "discount_total": 0, "p5": 0})
        if not prev:
            continue
        fv = prev["total_before_gst"]
        card = {"discount_mode": "total", "discount_total": 0, "p5": round(fv * share),
                "cash_in_agreement": choice, **({"gst_account_percent": g} if (g := GST[i % len(GST)]) else {})}  # fmt: skip
        b = a.call("POST", "/bookings", {"flat_id": f["id"], "customer_id": custs[i % len(custs)]["id"],
                                         "payment_plan_id": plan["id"], "booking_date": str(date.today()), "price": card})  # fmt: skip
        if b:
            rep["bookings"].append(
                {"id": b["id"], "choice": choice, "share": share, "gst": card.get("gst_account_percent")}
            )
    bks = list(db.bookings.find({"company_id": cid, "project_id": proj["id"]}, {"_id": 0}))
    inc = [b for b in bks if b.get("cash_in_agreement") == "included"]
    ign = [b for b in bks if b.get("cash_in_agreement") == "not_included"]
    check(
        "≥ per-option bookings each",
        len(inc) >= x.per_option and len(ign) >= x.per_option,
        included=len(inc),
        ignored=len(ign),
    )
    if not inc or not ign:
        Path(x.out).write_text(json.dumps(rep, indent=1, default=str))
        print("no bookings", json.dumps(ERRORS)[:1500])
        return 1
    # the 10 % cap at the booking stage (30 %): Account billed = the step with cap base A (+ Cash when Included)
    from services.money import pct_of

    edge, capped = 0, 0
    for b in bks:
        if err := CIA.disagreement(b):
            check("Q-210 agreement value / GST base / cap base", False, booking=b["id"], err=err)
        if b["status"] != "Active" or b.get("agreement_revisions"):
            continue
        A, P = b["account_agreed_paise"], b["cash_agreed_paise"]
        got_c, got_a = BR.billed(list(db.demands.find({"booking_id": b["id"]}, {"_id": 0})))
        base = A + P if b.get("cash_in_agreement") == "included" else A  # the rule written out again, not BR.step
        T = pct_of(A + P, 30)
        want_a = min(max(min(pct_of(A, 30), pct_of(base, 10)), T - P), A)
        want_c = min(P, T - want_a)
        if (got_c, got_a) != (want_c, want_a):
            check(
                "10 % cap at the 30 % booking stage", False, booking=b["id"], got=[got_c, got_a], want=[want_c, want_a]
            )
        capped += 1
        if b.get("cash_in_agreement") == "included" and P and pct_of(A, 10) < got_a <= pct_of(A + P, 10):
            edge += 1
    check("cap checked on every untouched Active booking", capped >= 2 * x.per_option - 4, n=capped)
    check("cap edge: Include bills Account above 10 % of A, within 10 % of A + Cash", edge > 0, n=edge)
    check("cash 0 Include == Ignore", all(not CIA.disagreement(b) for b in bks if not b["cash_agreed_paise"]),
          n=sum(1 for b in bks if not b["cash_agreed_paise"]))  # fmt: skip
    # cash edited after booking (agreement revision): Include follows A + current Cash, with a history row
    act = lambda L: [b for b in L if b["status"] == "Active" and not b.get("agreement_revisions")]  # noqa: E731
    edits = [*act(inc)[:3], *act(ign)[:3]]
    for b in edits:
        move = min(1_23_457_00, b["account_agreed_paise"] // 4)  # Cash + Account must stay the Total
        new_c, new_a = b["cash_agreed_paise"] + move, b["account_agreed_paise"] - move
        g = a.call("POST", f"/bookings/{b['id']}/agreement-revisions", {
            "cash_agreed": new_c / 100, "account_agreed": new_a / 100, "reason": "MC4 cash edited"})  # fmt: skip
        nb = db.bookings.find_one({"id": b["id"]}, {"_id": 0})
        av = a.call("GET", f"/bookings/{b['id']}/agreement") or {}
        want = nb["account_agreed_paise"] + (nb["cash_agreed_paise"] if b in inc else 0)
        rows = items(a.call("GET", "/history/record", entity_type="booking", entity_id=b["id"]))
        followed = [h for h in rows if "follows the edited cash" in json.dumps(h)]
        check("cash edit: agreement value follows", bool(g) and not CIA.disagreement(nb) and BR.cap_base(nb) == want
              and av.get("agreement_value_paise") == want + sum(l.get("total_paise") or 0 for l in nb["other_charges"]
                                                                if l.get("code") == "AGR_GST"),
              booking=b["id"], choice=b.get("cash_in_agreement"), agreement=av.get("agreement_value_paise"))  # fmt: skip
        check(
            "cash edit: history row only for Include",
            (len(followed) == 1) == (b in inc),
            booking=b["id"],
            rows=len(rows),
        )
    # cash receipts: some up to / over the limit
    for b in act(bks)[:12]:
        for amt in (random.choice([25_000, 60_000, 90_000, 1_10_000]), random.choice([0, 95_000, 1_30_000])):
            if amt:
                a.call("POST", "/payments", {"booking_id": b["id"], "against": "FLAT_VALUE", "payment_category": "Cash",
                                             "allocation": "auto", "amount": amt, "payment_date": str(date.today()),
                                             "payment_mode_id": modes["CASH"]["id"], "bank_account_id": None,
                                             "instrument": None})  # fmt: skip
    # a cancellation with a refund (one per option)
    for b in ([b for b in act(inc) if b["cash_agreed_paise"]][-1], [b for b in act(ign) if b["cash_agreed_paise"]][-1]):
        a.call("POST", "/payments", {"booking_id": b["id"], "against": "FLAT_VALUE", "payment_category": "Cash",
                                     "allocation": "auto", "amount": 40_000, "payment_date": str(date.today()),
                                     "payment_mode_id": modes["CASH"]["id"], "bank_account_id": None, "instrument": None})  # fmt: skip
        c = a.call(
            "POST", f"/bookings/{b['id']}/cancel", {"reason": "MC4 cancellation", "deduction": 0, "refund": 40_000}
        )
        nb = db.bookings.find_one({"id": b["id"]}, {"_id": 0})
        check("cancel + refund keeps the choice and Q-210", bool(c) and nb["status"] == "Cancelled"
              and nb.get("cash_in_agreement") == b.get("cash_in_agreement") and not CIA.disagreement(nb)
              and db.refunds.count_documents({"booking_id": b["id"]}) == 1, booking=b["id"])  # fmt: skip
    # an Account-only user's view: no band, no cash rows, no cash keys in a Powerful report
    ao = account_only_user(a, db, cid, code)
    for b in (inc[0], ign[0]):
        band = ao.call("GET", f"/bookings/{b['id']}/cash-band")
        rows = items(ao.call("GET", "/history/record", entity_type="booking", entity_id=b["id"]))
        check("Account-only: no band", band == {"enabled": False}, booking=b["id"])
        check(
            "Account-only: no cash history rows",
            not [h for h in rows if "cash" in json.dumps(h).lower()],
            booking=b["id"],
        )
    pw = ao.call("POST", "/powerful/sal/SAL-1", {"filters": {}}) or {}
    keys = set()

    def walk(o):
        if isinstance(o, dict):
            keys.update(o)
            [walk(v) for v in o.values()]
        elif isinstance(o, list):
            [walk(v) for v in o]

    walk(pw)
    check("Account-only: Powerful report carries no cash key", pw.get("account_only") is True
          and not [k for k in keys if "cash" in k.lower() or "p5" in k.lower()], keys=len(keys))  # fmt: skip
    by_id = {b["id"]: b for b in db.bookings.find({"company_id": cid}, {"_id": 0})}
    reg = [r for r in pw.get("register") or [] if by_id.get(r["booking_id"], {}).get("cash_in_agreement") == "included"]
    check("Account-only: an Included booking's register value is its Account figure (no cash inside)",
          reg and all(r["value"] == by_id[r["booking_id"]]["account_agreed_paise"] for r in reg), n=len(reg),
          sample=[(r["value"], by_id[r["booking_id"]]["account_agreed_paise"]) for r in reg[:3]])  # fmt: skip
    rep["failed"] = [c for c in rep["checks"] if not c["ok"]]
    Path(x.out).write_text(json.dumps(rep, indent=1, default=str))
    print(f"bookings Include {len(inc)} · Ignore {len(ign)} · checks {len(rep['checks'])} · failed {len(rep['failed'])} · "
          f"errors {len(ERRORS)}")  # fmt: skip
    return 1 if rep["failed"] or ERRORS else 0


if __name__ == "__main__":
    sys.exit(main())
