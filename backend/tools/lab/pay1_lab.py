"""phase-pay1 on a live-like copy (/root/ka/tools/pay1_run.sh; fake storage only). Lab copy writes: PINs, links, rights
ticks, project scopes, cheque clear / bounce / reverse.
- scope (Q-1510): clear, bounce, reverse × (one-project person, two-project person, all-projects person) × in / out of
  scope, on the website (after PAY1) and the app: outside → 404 on both, and nothing written (the payment, the booking's
  ledger, the payment's audit rows); inside → 200.
- twins (Q-1511): 30 in-scope calls (Owner, Accounts, the one-project person) on two identical copies — before PAY1
  (phase-bka5a) and after — the same payment ids: status, body (no request_id), payment, ledger, audit rows equal.
python tools/lab/pay1_lab.py scope --base URL --db DB --out F.json
python tools/lab/pay1_lab.py twins --base URL --db DB --base2 URL --db2 DB --out F.json"""

import argparse
import json
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bka3c_lab import BookLab, diffs, norm
from bka5a_lab import rid

ACT = {"clear": ("Pending", None, "finance.cheque.clear"), "bounce": ("Pending", {"reason": "pay1 lab"}, "finance.cheque.bounce"),
       "reverse": ("Cleared", {"reason": "pay1 lab"}, "finance.payment.reverse")}  # fmt: skip
RIGHTS = tuple(r for _, _, r in ACT.values()) + ("finance.payment.view",)


def lab(base, db, two: list, phones=False) -> BookLab:
    L = BookLab(base, db)
    L.db.users.update_many({"pin_phone": {"$regex": "^90000000"}}, {"$unset": {"pin_phone": ""}})
    L.people(("owner", "accounts", "partner"))
    for w in ("accounts", "partner"):
        L.tick(w, add=RIGHTS)
    L.db.users.update_one({"id": L.user("accounts")["id"]}, {"$set": {"project_scope": two}})
    L.db.users.update_one({"id": L.user("owner")["id"]}, {"$set": {"project_scope": ["*"]}})
    if phones:
        L.db.owner_app_links.update_many({"device_id": {"$regex": "^pay1-"}}, {"$set": {"status": "unlinked"}})
        L.key = {w: L.link(w, f"pay1-{w}-{uuid.uuid4().hex[:4]}") for w in ("owner", "accounts", "partner")}
    return L


def state(L, pid) -> dict:
    p = L.db.payments.find_one({"id": pid}, {"_id": 0})
    return {"payment": p, "ledger": sorted(L.db.ledger_entries.find({"booking_id": p["booking_id"]}, {"_id": 0}),
                                           key=lambda r: json.dumps(r, default=str, sort_keys=True)),
            "audit": sorted(L.db.audit_logs.find({"entity_id": pid}, {"_id": 0}), key=lambda r: str(r.get("created_at")))}  # fmt: skip


def pick(L, status, inside: bool, scope: list, used: set):
    q = {"company_id": L.home, "status": status, "id": {"$nin": list(used)}}
    if scope != ["*"]:
        q["project_id"] = {"$in" if inside else "$nin": scope}
    elif not inside:
        return None
    p = L.db.payments.find_one(q, {"id": 1}, sort=[("id", 1)])
    if p:
        used.add(p["id"])
    return p and p["id"]


def scope(a) -> dict:
    L0 = BookLab(a.base, a.db)
    L0.people(("partner",))
    one = L0.user("partner").get("project_scope") or []
    other = [
        p["id"] for p in L0.db.projects.find({"company_id": L0.home, "id": {"$nin": one}}, {"id": 1}).sort("id", 1)
    ]
    L = lab(a.base, a.db, one + other[:1], phones=True)
    who_scope = {"partner": one, "accounts": one + other[:1], "owner": ["*"]}
    out, used, bad = [], set(), []
    for act, (status, body, _) in ACT.items():
        for who, sc in who_scope.items():
            for inside in (True, False):
                pid = pick(L, status, inside, sc, used)
                if not pid:
                    out.append([act, who, inside, "n/a"])
                    continue
                before = state(L, pid)
                web = L.web(f"/payments/{pid}/{act}", who, body or {})
                row = [act, who, inside, web[0], web[1].get("code") or web[1].get("status")]
                if not inside:
                    L.unlock(who)
                    app = L.app(f"/payments/{pid}/{act}", who, body or {}, pin=False)
                    row += [app[0], app[1].get("code")]
                    if state(L, pid) != before or web[0] != 404 or app[0] != 404 or rid(web[1]) != rid(app[1]):
                        bad.append(row)
                elif web[0] != 200:
                    bad.append(row)
                out.append(row)
    return {"calls": out, "bad": bad, "outside_written": sum(1 for r in bad if not r[2]), "PASS": not bad}


def twins(a) -> dict:
    Ls = []
    for base, db in ((a.base, a.db), (a.base2, a.db2)):
        L0 = BookLab(base, db)
        L0.people(("partner",))
        one = L0.user("partner").get("project_scope") or []
        Ls.append((lab(base, db, one), one))
    (Lb, one), (La, _) = Ls
    used, res = set(), {"calls": 0, "equal": 0, "differences": [], "statuses": {}}
    plan = [
        (w, act)
        for w in ("owner", "accounts", "partner")
        for act in ("clear",) * 4 + ("bounce",) * 3 + ("reverse",) * 3
    ]
    for who, act in plan:
        status, body, _ = ACT[act]
        pid = pick(Lb, status, True, {"owner": ["*"], "accounts": one, "partner": one}[who], used)
        if not pid:
            continue
        rb, ra = Lb.web(f"/payments/{pid}/{act}", who, body or {}), La.web(f"/payments/{pid}/{act}", who, body or {})
        res["calls"] += 1
        k = f"{act} {who} {rb[0]}"
        res["statuses"][k] = res["statuses"].get(k, 0) + 1
        d = diffs(norm({"status": ra[0], "body": rid(ra[1]), **state(La, pid)}, {}),
                  norm({"status": rb[0], "body": rid(rb[1]), **state(Lb, pid)}, {}))  # fmt: skip
        if d:
            res["differences"].append({"pid": pid, "act": act, "who": who, "diff": d[:6]})
        else:
            res["equal"] += 1
    res["PASS"] = res["calls"] == res["equal"] >= 30
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=("scope", "twins"))
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--base2")
    ap.add_argument("--db2")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)
    R = globals()[a.part](a)
    Path(a.out).write_text(json.dumps(R, indent=1, default=str))
    print(json.dumps({k: v for k, v in R.items() if k not in ("differences", "calls")}, default=str)[:3000])


if __name__ == "__main__":
    main()
