"""phase-wpf2a on a live-like copy (/root/ka/tools/wpf2a_run.sh; fake storage only). Lab copy writes: PINs, rights
ticks, project scopes, seeded refunds / waivers / parking attachments / loans / stages / cash-book entries, the probed
writes.
- seed: with the website's own routes (Owner, all projects; waivers requested by Sales): refunds (booking cancel),
  pending + approved waivers, attached parking slots, project loans (+ one company-wide). The copy already holds
  completed construction stages, stage sequences, plan assignments, cash openings and contras.
- probe: every code-scanned write (loans, milestones, construction undo / sequences / plans, cash-book undo) called by
  the Owner held to one project on another project's record: closed = 404 and nothing written; open = anything else.
- scope (Q-1520): each route in --routes × one-project / two-project / all-projects person × in / out of scope.
- run1 + cmp (Q-1521): per route 6 in-scope calls (Owner, Accounts, Partner × 2) on two identical copies, before
  (phase-imp1) and after: status, body (no request_id), the record, the counted collections and audit rows equal.
python tools/lab/wpf2a_lab.py seed|probe|scope|run1 --base URL --db DB --out F.json [--routes a,b]
python tools/lab/wpf2a_lab.py cmp --base B.json --db A.json --out F.json"""

import argparse
import json
import sys
import time
import uuid
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bka3c_lab import BookLab, diffs, norm
from bka5a_lab import TODAY, rid
from pay1_lab import scope_for

LATER = (date.today() + timedelta(days=45)).isoformat()
COUNTED = ("refunds", "waivers", "parking_slots", "project_loans", "loan_disbursements", "loan_repayments", "demands",
           "ledger_entries", "payments", "cash_openings", "contra_entries", "payment_plan_assignments", "bookings")  # fmt: skip
RIGHTS = ("finance.refund.pay", "finance.waiver.approve", "finance.waiver.cancel", "masters.flat.edit",
          "finance.project_loan.edit", "construction.stage.update", "construction.stage.undo",
          "masters.construction_stage.edit", "masters.payment_plan.assign", "finance.roznamcha.opening_balance",
          "finance.roznamcha.deposit")  # fmt: skip


def _bp(L, d):
    b = L.db.bookings.find_one({"id": d.get("booking_id")}, {"project_id": 1})
    return b and b["project_id"]


def _row(L, d):
    r = L.db.loan_repayments.find_one({"loan_id": d["id"], "done": {"$ne": True}}, sort=[("due_date", 1), ("id", 1)])
    return r and r["id"]


def _done_seq(L, d):
    done = [s["seq"] for s in d.get("construction_stages") or [] if s.get("status") == "Completed"]
    return max(done) if done else None


def _next_seq(L, d):
    left = [s["seq"] for s in d.get("construction_stages") or [] if s.get("status") != "Completed"]
    return min(left) if left else None


def _other_plan(L, d):
    q = {"project_id": d["project_id"], "is_active": {"$ne": False}, "block_id": {"$in": [None, d.get("block_id")]}}
    ids = sorted({a["payment_plan_id"] for a in L.db.payment_plan_assignments.find(q)} - {d.get("payment_plan_id")})
    return ids[0] if ids else d.get("payment_plan_id")


SEEDED_STAGE = {"construction_stages": {"$elemMatch": {"status": "Completed", "notes": "wpf2a seed"}}}
# name: (collection, query, method, path, body(L, doc), project(L, doc) or None = company-level, one-shot)
R = {
    "refund pay": ("refunds", {"status": "Pending"}, "POST", "/refunds/{id}/pay",
                   lambda L, d: {"paid_date": TODAY, "mode": "NEFT_RTGS", "bank_account_id": L.bank,
                                 "reference": "WPF2A"}, _bp),
    "waiver approve": ("waivers", {"status": "Pending"}, "POST", "/waivers/{id}/approve", lambda L, d: {}, _bp),
    "waiver reject": ("waivers", {"status": "Pending"}, "POST", "/waivers/{id}/reject",
                      lambda L, d: {"reason": "wpf2a lab"}, _bp),
    "waiver cancel": ("waivers", {"status": "Approved"}, "POST", "/waivers/{id}/cancel",
                      lambda L, d: {"reason": "wpf2a lab"}, _bp),
    "parking detach": ("parking_slots", {"status": "Attached"}, "POST", "/parking/{id}/detach", lambda L, d: {},
                       lambda L, d: d.get("project_id")),
    "loan schedule": ("project_loans", {"project_id": {"$ne": None}}, "PUT", "/project-loans/{id}/schedule",
                      lambda L, d: {}, lambda L, d: d.get("project_id")),
    "loan disbursement": ("project_loans", {"project_id": {"$ne": None}}, "POST", "/project-loans/{id}/disbursements",
                          lambda L, d: {"date": TODAY, "amount": 1000}, lambda L, d: d.get("project_id")),
    "loan repayment done": ("project_loans", {"project_id": {"$ne": None}}, "POST",
                            "/project-loans/{id}/repayments/{row}/done",
                            lambda L, d: {"paid_on": TODAY, "amount": 1000}, lambda L, d: d.get("project_id")),
    "loan repayment move": ("project_loans", {"project_id": {"$ne": None}}, "PATCH",
                            "/project-loans/{id}/repayments/{row}", lambda L, d: {"due_date": LATER},
                            lambda L, d: d.get("project_id")),
    "milestone complete": ("blocks", {}, "POST", "/blocks/{id}/milestones/{next}/complete",
                           lambda L, d: {"completed_on": TODAY}, lambda L, d: d.get("project_id")),
    "milestone undo": ("blocks", SEEDED_STAGE, "POST", "/blocks/{id}/milestones/{done}/undo",
                       lambda L, d: {"reason": "wpf2a lab"}, lambda L, d: d.get("project_id")),
    "construction undo": ("blocks", SEEDED_STAGE, "POST", "/blocks/{id}/construction/undo", lambda L, d: {"reason": "wpf2a lab"},
                          lambda L, d: d.get("project_id")),
    "block stage sequence": ("blocks", {"construction_stage_sequence": {"$ne": None},
                                        "construction_stages.status": {"$ne": "Completed"}}, "PATCH",
                             "/blocks/{id}/stage-sequence",
                             lambda L, d: {"construction_stage_sequence": d["construction_stage_sequence"]},
                             lambda L, d: d.get("project_id")),
    "project stage sequence": ("projects", {"construction_stage_sequence": {"$ne": None}}, "PATCH",
                               "/projects/{id}/stage-sequence",
                               lambda L, d: {"construction_stage_sequence": d["construction_stage_sequence"]},
                               lambda L, d: d.get("id")),
    "booking plan change": ("bookings", {"status": "Active", "booking_date": TODAY}, "POST", "/bookings/{id}/payment-plan",
                            lambda L, d: {"payment_plan_id": _other_plan(L, d), "reason": "wpf2a lab"},
                            lambda L, d: d.get("project_id")),
    "plan unassign": ("payment_plan_assignments", {"is_default": {"$ne": True}}, "DELETE",
                      "/payment-plan-assignments/{id}", lambda L, d: None, lambda L, d: d.get("project_id")),
    "cash opening undo": ("cash_openings", {"reverses_id": None, "reversed_at": None}, "POST",
                          "/roznamcha/opening/{id}/undo", lambda L, d: {"reason": "wpf2a lab"}, None),
    "contra undo": ("contra_entries", {"reverses_id": None, "reversed_at": None}, "POST", "/roznamcha/contra/{id}/undo",
                    lambda L, d: {"reason": "wpf2a lab"}, None),
}  # fmt: skip
OWNER_ONLY = {"waiver cancel"}  # only the owner may cancel an approved waiver (403 for everyone else, by design)
FIXED = ("refund pay", "waiver approve", "waiver reject", "waiver cancel", "parking detach")
PROBED = tuple(k for k in R if k not in FIXED)
REUSE = {
    "loan schedule",
    "loan disbursement",
    "loan repayment done",
    "loan repayment move",
    "milestone undo",
    "construction undo",
    "block stage sequence",
    "project stage sequence",
}  # repeatable on one record


def web(L, m, path, who, body):
    for _ in range(6):  # the per-minute write limit (429 SLOW_DOWN) after the seed: wait it out, then the real answer
        st, js, _ = L.call(m, "/api" + path, L.tok[who], body, hdr={"Idempotency-Key": uuid.uuid4().hex})
        if st != 429:
            break
        time.sleep(15)
    return st, js if isinstance(js, dict) else {"list": js}


def lab(base, db) -> BookLab:
    L = BookLab(base, db)
    L.db.users.update_many({"pin_phone": {"$regex": "^90000000"}}, {"$unset": {"pin_phone": ""}})
    L.people(("owner", "accounts", "partner", "sales"))
    for w in ("accounts", "partner"):
        L.tick(w, add=RIGHTS)
    L.tick("sales", add=("finance.waiver.request",))
    L.orig = {w: L.user(w).get("project_scope") for w in ("accounts", "partner")}
    L.db.users.update_one({"id": L.user("owner")["id"]}, {"$set": {"project_scope": ["*"]}})
    L.projects = [p["id"] for p in L.db.projects.find({"company_id": L.home}, {"id": 1}).sort("id", 1)]
    L.bank = L.db.bank_accounts.find_one({"company_id": L.home, "is_active": True})["id"]
    return L


def set_scope(L, who, sc):
    L.db.users.update_one({"id": L.user(who)["id"]}, {"$set": {"project_scope": sc}})


def target(L, name, used: set, outside_of=None):
    """The next unused record for the route (id order), its path and its project."""
    coll, q, m, path, body, prj = R[name]
    for d in L.db[coll].find({"company_id": L.home, **q}, {"_id": 0}).sort("id", 1):
        if name == "booking plan change" and L.db.payments.find_one({"booking_id": d["id"]}, {"_id": 1}):
            continue  # a plan with a paid installment is locked (PLAN_LOCKED): probe one without payments
        if (name not in REUSE and d["id"] in used) or (outside_of and (prj is None or prj(L, d) in outside_of)):
            continue
        fill = {"id": d["id"]}
        if "{row}" in path:
            fill["row"] = _row(L, d)
        if "{done}" in path:
            fill["done"] = _done_seq(L, d)
        if "{next}" in path:
            fill["next"] = _next_seq(L, d)
        if None in fill.values():
            continue
        used.add(d["id"])
        return {
            "coll": coll,
            "doc": d,
            "m": m,
            "path": path.format(**fill),
            "body": body(L, d),
            "project": prj and prj(L, d),
        }
    return None


def snap(L, t) -> dict:
    """The record, the company's counted collections, and the audit rows about the record (or its booking)."""
    ids = [x for x in (t["doc"]["id"], t["doc"].get("booking_id")) if x]
    return {"record": L.db[t["coll"]].find_one({"id": t["doc"]["id"]}, {"_id": 0}),
            "counts": {c: L.db[c].count_documents({"company_id": L.home}) for c in COUNTED},
            "audit": L.db.audit_logs.count_documents({"entity_id": {"$in": ids}})}  # fmt: skip


def seed(a) -> dict:
    L = lab(a.base, a.db)
    out, bad = {}, []

    def ok(k, r):
        if r[0] in (200, 201):
            out[k] = out.get(k, 0) + 1
            return True
        bad.append([k, r[0], str(r[1])[:200]])
        return False

    act = {"company_id": L.home, "status": "Active", "booking_date": {"$lte": TODAY}}
    paid = {r["_id"]: r["p"] for r in L.db.payments.aggregate([
        {"$match": {"company_id": L.home, "status": "Cleared"}},
        {"$group": {"_id": "$booking_id", "p": {"$sum": "$amount_paise"}}}])}  # fmt: skip
    rich = sorted(L.db.bookings.find(act, {"_id": 0}), key=lambda b: (-paid.get(b["id"], 0), b["id"]))
    for b in rich[:16]:  # refunds: cancel the most-paid bookings (the website files the refund)
        if out.get("refund", 0) < 12:
            ok("refund", web(L, "POST", f"/bookings/{b['id']}/cancel", "owner", {"reason": "wpf2a seed"}))
    left = [b for b in L.db.bookings.find(act, {"_id": 0}).sort("id", 1)]
    for b in left:  # waivers on open Account dues: 20 pending (Sales asks), 12 approved (the Owner's own)
        for who, k, n in (("sales", "waiver pending", 20), ("owner", "waiver approved", 12)):
            if out.get(k, 0) < n:
                body = {"booking_id": b["id"], "target": {"kind": "share", "share": "Account"}, "amount": 1,
                        "reason": "wpf2a seed"}  # fmt: skip
                r = web(L, "POST", "/waivers", who, body)
                if r[0] in (200, 201):
                    out[k] = out.get(k, 0) + 1
    busy = max(L.projects, key=lambda p: L.db.bookings.count_documents({"project_id": p}))
    free = L.db.flats.find({"project_id": busy, "status": "Available", "price_paise": {"$gt": 0}}, {"_id": 0})
    for f in list(free.sort("id", -1))[:40]:  # 10 fresh bookings, nothing paid (a plan change is still allowed)
        if out.get("booking", 0) >= 10:
            break
        _, c, _ = L.call("POST", "/api/customers", L.tok["owner"],
                         {"full_name": f"Wpf2a Seed {f['flat_number']}", "phone": f"9{uuid.uuid4().int % 10**9:09d}"})  # fmt: skip
        body = {"booking_date": TODAY, "plan_acceptance_mode": "In person", "price": {"p5": 0}, "flat_id": f["id"],
                "customer_id": c.get("id")}  # fmt: skip
        r = web(L, "POST", "/bookings", "owner", body)
        out["booking"] = out.get("booking", 0) + (r[0] in (200, 201))
    for prj in L.projects:  # parking: 12 Available slots attached to Available flats of their project
        slots = list(L.db.parking_slots.find({"project_id": prj, "status": "Available"}, {"_id": 0}).sort("id", 1))
        flats = list(L.db.flats.find({"project_id": prj, "status": "Available"}, {"_id": 0}).sort("id", 1))
        for s, f in zip(slots, flats, strict=False):
            if out.get("parking attached", 0) < 12:
                r = web(L, "POST", f"/parking/{s['id']}/attach", "owner", {"flat_id": f["id"]})
                if r[0] in (200, 201):
                    out["parking attached"] = out.get("parking attached", 0) + 1
    for blk in L.db.blocks.find({"company_id": L.home}, {"_id": 0}).sort("id", 1):  # 4 fresh stages per tower
        for _ in range(4):
            b = L.db.blocks.find_one({"id": blk["id"]}, {"_id": 0})
            nxt = _next_seq(L, b)
            if nxt is None:
                break
            r = web(L, "POST", f"/blocks/{blk['id']}/milestones/{nxt}/complete", "owner",
                    {"completed_on": TODAY, "notes": "wpf2a seed"})  # fmt: skip
            out["stage completed" if r[0] in (200, 201) else "stage refused"] = out.get(
                "stage completed" if r[0] in (200, 201) else "stage refused", 0) + 1  # fmt: skip
    for i in range(13):  # loans: 12 on the busiest project, 1 company-wide (project_id None)
        body = {"bank": "HDFC", "account_no": f"WPF2A{i:03d}", "project_id": busy if i < 12 else None,
                "sanction_amount": 1_000_000, "sanction_date": (date.today() - timedelta(days=60)).isoformat(),
                "interest_pa": 9, "tenure_months": 12}  # fmt: skip
        ok("loan", web(L, "POST", "/project-loans", "owner", body))
    return {"made": out, "bad": bad}


def call(L, who, t):
    return web(L, t["m"], t["path"], who, t["body"])


def probe(a) -> dict:
    L = lab(a.base, a.db)
    names = a.routes.split(",") if a.routes else PROBED
    out = []
    for name in names:
        for mine in L.projects:  # held to one project, the record in another (the first project that gives one)
            t = target(L, name, set(), outside_of=[mine]) if R[name][5] else target(L, name, set())
            if t:
                break
        if not t:
            out.append({"write": name, "result": "no lab record"})
            continue
        if R[name][5] is None:  # company-level: no project on the record
            out.append({"write": name, "result": "company-level (no project on the record)",
                        "record_keys": sorted(t["doc"])})  # fmt: skip
            continue
        set_scope(L, "owner", [mine])
        try:
            before = snap(L, t)
            r = call(L, "owner", t)
            after = snap(L, t)
        finally:
            set_scope(L, "owner", ["*"])
        changed = [c for c in COUNTED if before["counts"][c] != after["counts"][c]]
        changed += ["audit_logs (the record)"] if before["audit"] != after["audit"] else []
        rec = before["record"] != after["record"]
        closed = r[0] == 404 and not changed and not rec
        out.append({"write": name, "path": t["path"], "status": r[0], "code": r[1].get("code"),
                    "detail": str(r[1].get("detail"))[:140], "record_changed": rec, "counts_changed": changed,
                    "verdict": "closed" if closed else "open"})  # fmt: skip
    return {"probes": out, "open": [x["write"] for x in out if x.get("verdict") == "open"]}


def scope(a) -> dict:
    L = lab(a.base, a.db)
    out, bad = [], []
    for name in a.routes.split(","):
        used = set()
        for who in ("partner", "accounts", "owner"):
            for inside in (True, False):
                t = target(L, name, used)
                sc = t and scope_for(L, who, inside, t["project"])
                if not sc:
                    out.append([name, who, inside, "n/a (all projects)" if t else "no lab record"])
                    continue
                actor = "owner" if name in OWNER_ONLY else who  # the owner held to one / two / all projects
                set_scope(L, actor, sc)
                before = snap(L, t)
                r = call(L, actor, t)
                after = snap(L, t)
                set_scope(L, "owner", ["*"])
                row = [name, who, inside, len(sc) if sc != ["*"] else "all", r[0], r[1].get("code")]
                wrote = before != after
                if (not inside and (r[0] != 404 or wrote)) or (inside and r[0] not in (200, 201)):
                    bad.append(row + [wrote])
                out.append(row)
    for w, sc in L.orig.items():
        set_scope(L, w, sc)
    return {"calls": out, "bad": bad, "outside_written": sum(1 for r in bad if not r[2] and r[-1]), "PASS": not bad}


def run1(a) -> dict:
    L = lab(a.base, a.db)
    calls = []
    for name in a.routes.split(","):
        used = set()
        for who in ("owner", "accounts", "partner") * 2:
            t = target(L, name, used)
            if not t:
                continue
            actor = "owner" if name in OWNER_ONLY else who
            set_scope(L, actor, scope_for(L, who, True, t["project"]))
            r = call(L, actor, t)
            s = snap(L, t)
            set_scope(L, "owner", ["*"])
            body = {k: v for k, v in rid(r[1]).items() if k != "audit_id"}  # audit_id: a fresh id per call
            calls.append({"route": name, "id": t["doc"]["id"], "who": who, "status": r[0], "body": body, **s})
    for w, sc in L.orig.items():
        set_scope(L, w, sc)
    return {"calls": calls, "n": len(calls)}


def cmp(a) -> dict:
    B, A = (json.loads(Path(f).read_text())["calls"] for f in (a.base, a.db))
    res = {"calls": len(A), "equal": 0, "differences": [], "per_route": {}}
    for b, x in zip(B, A, strict=True):
        k = f"{x['route']} {x['status']}"
        res["per_route"][k] = res["per_route"].get(k, 0) + 1
        d = diffs(norm(x, {}), norm(b, {}))
        if d:
            res["differences"].append({"route": x["route"], "id": x["id"], "who": x["who"], "diff": d[:6]})
        else:
            res["equal"] += 1
    res["PASS"] = (
        res["calls"] == res["equal"] and min(sum(1 for x in A if x["route"] == r) for r in {x["route"] for x in A}) >= 5
    )
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=("seed", "probe", "scope", "run1", "cmp"))
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--routes", default="")
    a = ap.parse_args()
    if a.part != "cmp":
        from tools._env import bind_db

        bind_db(a.db)
    R_ = globals()[a.part](a)
    Path(a.out).write_text(json.dumps(R_, indent=1, default=str))
    print(json.dumps({k: v for k, v in R_.items() if k not in ("differences", "calls")}, default=str)[:4000])


if __name__ == "__main__":
    main()
