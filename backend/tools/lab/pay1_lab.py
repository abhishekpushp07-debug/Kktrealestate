"""phase-pay1 on a live-like copy (/root/ka/tools/pay1_run.sh; fake storage only). Lab copy writes: PINs, links, rights
ticks, project scopes, cheque clear / bounce / reverse.
- scope (Q-1510): clear, bounce, reverse × (one-project person, two-project person, all-projects person) × in / out of
  scope, on the website (after PAY1) and the app: outside → 404 on both, and nothing written (the payment, the booking's
  ledger, the payment's audit rows); inside → 200.
- seed: before the copy is split, 8 cheques in hand (Pending) on each project's roomiest bookings (the live copy holds 1).
- run1 + cmp (Q-1511): 30 in-scope calls (Owner, Accounts, the one-project person) on two identical copies — before
  PAY1 (phase-bka5a) and after — the same payment ids: status, body (no request_id), payment, ledger, audit rows equal.
- probe (WPF2, measure only): the Owner held to one project calls the other money writes on another project's records;
  status, code, and whether the record or its audit rows changed.
python tools/lab/pay1_lab.py seed|scope|run1|probe --base URL --db DB --out F.json
python tools/lab/pay1_lab.py cmp --base B.json --db A.json --out F.json"""

import argparse
import json
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bka3c_lab import BookLab, diffs, norm
from bka5a_lab import TODAY, rid

ACT = {"clear": ("Pending", None, "finance.cheque.clear"), "bounce": ("Pending", {"reason": "pay1 lab"}, "finance.cheque.bounce"),
       "reverse": ("Cleared", {"reason": "pay1 lab"}, "finance.payment.reverse")}  # fmt: skip
RIGHTS = tuple(r for _, _, r in ACT.values()) + ("finance.payment.view",)


def lab(base, db, phones=False) -> BookLab:
    L = BookLab(base, db)
    L.db.users.update_many({"pin_phone": {"$regex": "^90000000"}}, {"$unset": {"pin_phone": ""}})
    L.people(("owner", "accounts", "partner"))
    for w in ("accounts", "partner"):
        L.tick(w, add=RIGHTS)
    L.orig = {w: L.user(w).get("project_scope") for w in ("accounts", "partner")}
    L.scope("owner", ["*"])
    L.modes = {m["code"]: m["id"] for m in L.db.payment_modes.find({"company_id": L.home, "is_active": True})}
    L.bank = L.db.bank_accounts.find_one({"company_id": L.home, "is_active": True})["id"]
    L.projects = [p["id"] for p in L.db.projects.find({"company_id": L.home}, {"id": 1}).sort("id", 1)]
    if phones:
        L.db.owner_app_links.update_many({"device_id": {"$regex": "^pay1-"}}, {"$set": {"status": "unlinked"}})
        L.key = {w: L.link(w, f"pay1-{w}-{uuid.uuid4().hex[:4]}") for w in ("owner", "accounts", "partner")}
    return L


def _scope(L, who, sc):
    L.db.users.update_one({"id": L.user(who)["id"]}, {"$set": {"project_scope": sc}})


BookLab.scope = _scope


def state(L, pid) -> dict:
    p = L.db.payments.find_one({"id": pid}, {"_id": 0})
    return {"payment": p, "ledger": sorted(L.db.ledger_entries.find({"booking_id": p["booking_id"]}, {"_id": 0}),
                                           key=lambda r: json.dumps(r, default=str, sort_keys=True)),
            "audit": sorted(L.db.audit_logs.find({"entity_id": pid}, {"_id": 0}), key=lambda r: str(r.get("created_at")))}  # fmt: skip


def pick(L, status, used: set, project=None):
    q = {"company_id": L.home, "status": status, "id": {"$nin": list(used)}}
    if project:
        q["project_id"] = project
    p = L.db.payments.find_one(q, {"id": 1, "project_id": 1}, sort=[("id", 1)])
    if p:
        used.add(p["id"])
    return p and (p["id"], p["project_id"])


def scope_for(L, who, inside, prj):
    """The person's project list for this call: one project / two projects / all, with prj inside or outside it."""
    rest = [x for x in L.projects if x != prj]
    if who == "owner":
        return ["*"] if inside else None
    if who == "partner":
        return [prj] if inside else rest[:1]
    return [prj, rest[0]] if inside else rest[:2]


def scope(a) -> dict:
    L = lab(a.base, a.db, phones=True)
    out, used, bad = [], set(), []
    for act, (status, body, _) in ACT.items():
        for who in ("partner", "accounts", "owner"):
            for inside in (True, False):
                got = pick(L, status, used)
                sc = got and scope_for(L, who, inside, got[1])
                if not sc:
                    out.append([act, who, inside, "n/a (all projects)" if got else "no lab payment"])
                    continue
                pid = got[0]
                L.scope(who, sc)
                before = state(L, pid)
                web = L.web(f"/payments/{pid}/{act}", who, body or {})
                row = [
                    act,
                    who,
                    inside,
                    len(sc) if sc != ["*"] else "all",
                    web[0],
                    web[1].get("code") or web[1].get("status"),
                ]
                if not inside:
                    L.unlock(who)
                    app = L.app(f"/payments/{pid}/{act}", who, body or {}, pin=False)
                    row += [app[0], app[1].get("code")]
                    if state(L, pid) != before or web[0] != 404 or app[0] != 404 or rid(web[1]) != rid(app[1]):
                        bad.append(row)
                elif web[0] != 200:
                    bad.append(row)
                out.append(row)
    for w, sc in L.orig.items():  # the next lab on this copy sees the people as they were
        L.scope(w, sc)
    return {"calls": out, "bad": bad, "outside_written": sum(1 for r in bad if not r[2]), "PASS": not bad}


def seed(a) -> dict:
    L = lab(a.base, a.db)
    q = {"company_id": L.home, "status": "Active", "booking_date": {"$lte": TODAY}}
    paid = {r["_id"]: r["p"] for r in L.db.payments.aggregate([
        {"$match": {"company_id": L.home, "payment_category": "Account", "status": {"$in": ["Cleared", "Pending"]}}},
        {"$group": {"_id": "$booking_id", "p": {"$sum": "$amount_paise"}}}])}  # fmt: skip
    room = sorted(((b.get("account_agreed_paise") or 0) - paid.get(b["id"], 0), b["id"]) for b in L.db.bookings.find(q))
    made, bad = {}, []
    for n, (_, bid) in enumerate([x for x in room[::-1] if x[0] >= 200_000][:40]):
        body = {"booking_id": bid, "payment_date": TODAY, "amount": 1000 + n, "payment_mode_id": L.modes["CHEQUE"],
                "bank_account_id": L.bank, "payment_category": "Account",
                "instrument": {"number": f"PAY1{n:02d}", "date": TODAY, "bank_name": "HDFC"}}  # fmt: skip
        r = L.web("/payments", "owner", body)
        if r[0] in (200, 201) and r[1].get("status") == "Pending":
            made[r[1]["project_id"]] = made.get(r[1]["project_id"], 0) + 1
        else:
            bad.append([bid, r[0], str(r[1])[:160]])
    return {"pending_made": made, "bad": bad, "PASS": not bad and sum(made.values()) == 40}


def run1(a) -> dict:
    L = lab(a.base, a.db)
    used, calls = set(), []
    plan = [(w, act) for w in ("owner", "accounts", "partner") for act in ("clear",) * 4 + ("bounce",) * 3 + ("reverse",) * 3]  # fmt: skip
    for who, act in plan:
        status, body, _ = ACT[act]
        got = pick(L, status, used)
        if got:
            L.scope(who, scope_for(L, who, True, got[1]))
            r = L.web(f"/payments/{got[0]}/{act}", who, body or {})
            calls.append({"pid": got[0], "act": act, "who": who, "status": r[0], "body": rid(r[1]), **state(L, got[0])})
    return {"calls": calls, "n": len(calls)}


def cmp(a) -> dict:
    B, A = (json.loads(Path(f).read_text())["calls"] for f in (a.base, a.db))
    res = {"calls": len(A), "equal": 0, "differences": [], "statuses": {}}
    for b, x in zip(B, A, strict=True):
        k = f"{x['act']} {x['who']} {x['status']}"
        res["statuses"][k] = res["statuses"].get(k, 0) + 1
        d = diffs(norm(x, {}), norm(b, {}))
        if d:
            res["differences"].append({"pid": x["pid"], "act": x["act"], "who": x["who"], "diff": d[:6]})
        else:
            res["equal"] += 1
    res["PASS"] = res["calls"] == res["equal"] >= 30
    return res


def probe(a) -> dict:
    L = lab(a.base, a.db)
    held = L.db.bookings.aggregate(
        [{"$match": {"company_id": L.home}}, {"$group": {"_id": "$project_id", "n": {"$sum": 1}}}]
    )
    mine = [min(held, key=lambda r: (r["n"], r["_id"]))["_id"]]  # the smaller project; the records sit in the other
    bprj = {b["id"]: b["project_id"] for b in L.db.bookings.find({"company_id": L.home}, {"id": 1, "project_id": 1})}
    fprj = {f["id"]: f.get("project_id") for f in L.db.flats.find({"company_id": L.home}, {"id": 1, "project_id": 1})}

    def outside(coll, prj, q=None, n=0):
        rows = [r for r in L.db[coll].find({"company_id": L.home, **(q or {})}, {"_id": 0}).sort("id", 1)]
        rows = [r for r in rows if prj(r) and prj(r) not in mine]
        return rows[n] if len(rows) > n else None

    wv, rf = (lambda r: bprj.get(r.get("booking_id"))), (lambda r: bprj.get(r.get("booking_id")))
    sl = lambda r: r.get("project_id") or fprj.get(r.get("flat_id"))
    bk = lambda r: r.get("project_id")
    free = next((f for f in L.db.flats.find({"company_id": L.home, "status": "Available"}, {"_id": 0}).sort("id", 1)
                 if f.get("project_id") not in mine), None)  # fmt: skip
    plan = [
        ("waiver approve", "waivers", outside("waivers", wv, {"status": "Pending"}), "/waivers/{}/approve", {}),
        ("waiver reject", "waivers", outside("waivers", wv, {"status": "Pending"}), "/waivers/{}/reject", {"reason": "pay1 probe"}),
        ("waiver cancel", "waivers", outside("waivers", wv, {"status": "Approved"}), "/waivers/{}/cancel", {"reason": "pay1 probe"}),
        ("refund pay", "refunds", outside("refunds", rf, {"status": {"$ne": "Paid"}}), "/refunds/{}/pay", {"paid_date": TODAY, "mode": "CASH"}),
        ("parking detach", "parking_slots", outside("parking_slots", sl, {"status": {"$ne": "Allotted"}, "flat_id": {"$ne": None}}), "/parking/{}/detach", {}),
        ("parking attach", "parking_slots", outside("parking_slots", sl, {"status": "Available"}), "/parking/{}/attach", {"flat_id": free and free["id"]}),
        ("demand void", "demands", outside("demands", wv, {"status": "Open"}), "/demands/{}/void", {"reason": "pay1 probe"}),
        ("booking cancel", "bookings", outside("bookings", bk, {"status": "Active"}), "/bookings/{}/cancel", {"reason": "pay1 probe"}),
    ]  # fmt: skip
    L.scope("owner", mine)
    out = []
    try:
        for name, coll, doc, path, body in plan:
            if not doc:
                out.append({"write": name, "result": "no lab record"})
                continue
            before, aud = (
                L.db[coll].find_one({"id": doc["id"]}, {"_id": 0}),
                L.db.audit_logs.count_documents({"entity_id": doc["id"]}),
            )
            r = L.web(path.format(doc["id"]), "owner", body)
            after = L.db[coll].find_one({"id": doc["id"]}, {"_id": 0})
            out.append({"write": name, "status": r[0], "code": r[1].get("code"), "detail": str(r[1].get("detail"))[:120],
                        "record_changed": after != before,
                        "audit_added": L.db.audit_logs.count_documents({"entity_id": doc["id"]}) - aud})  # fmt: skip
    finally:
        L.scope("owner", ["*"])
    gaps = [x["write"] for x in out if x.get("record_changed") or 0 < (x.get("status") or 0) < 300]
    return {"probes": out, "gaps": gaps, "mine": mine}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=("seed", "scope", "run1", "cmp", "probe"))
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from tools._env import bind_db

    if a.part != "cmp":
        bind_db(a.db)
    R = globals()[a.part](a)
    Path(a.out).write_text(json.dumps(R, indent=1, default=str))
    print(json.dumps({k: v for k, v in R.items() if k not in ("differences", "calls")}, default=str)[:3000])


if __name__ == "__main__":
    main()
