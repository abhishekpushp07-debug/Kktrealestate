"""phase-bka5a on scratch copies (/root/ka/tools/bka5a_run.sh; fake storage only). Persons on linked phones: owner, accounts,
sales (no P5 right), partner (one project). Lab copy writes: PINs, links, customers, twin bookings, payments, one lock.
- twins (Q-1500): 40 twin bookings made alike on the website; one payment scenario each, on the website for one twin and on
  the app (after /unlock) for the other: NEFT/UPI/DD with bank + reference (auto / manual), P5 cash, part payments, the GST
  line (other charge), cheque pending → clear / bounce, cleared → reverse, over the cap, and the website's refusals (no
  bank / reference, before the booking date, the wrong share), by Owner, Accounts and Sales. Compared: the answers and
  every row tied to the booking (booking, payments, ledger, demands, audit, notifications, documents, letters);
- pin (JRN-952): no stamp / a 130 s stamp → 401 PIN_REQUIRED, nothing written; a stamp is spent by one attempt;
- reads (REQ-1558, Q-1504): every new read route, app vs website for each person (lists joined part after part),
  another project's payment → 404; the P5 scan: P5 keys/values in an app answer that the website's lacks → 0;
- races (Q-1501): 100 same-booking pairs (phone/phone, phone/website) at one barrier + 20 keys × 10 replays;
  each booking: payments = 201 answers, distinct receipt numbers, the ledger unchanged by the website's own rebuild;
- lock (REQ-1555/1556): 10 payments in flight while the company locks → each whole or absent; then 409, nothing written;
- gap (Q-1502): receipt / P5 receipt numbers made in the run: unique and gap-free.
python tools/lab/bka5a_lab.py --base URL --db DB --out F.json --part twins|races"""

import argparse
import json
import os
import sys
import threading
import time
import uuid
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bka3c_lab import BookLab, diffs, norm, strip_via, twin_customers, twin_flats
from oa2_common import V1

S = V1 + "/sales"
BD = (date.today() - timedelta(days=20)).isoformat()
TODAY = date.today().isoformat()
TIED = ("payments", "ledger_entries", "demands")
SINCE = ("audit_logs", "notifications", "generated_documents", "letter_queue")
LK, UL = "482915", "7391046285"


def setup(a) -> BookLab:
    L = BookLab(a.base, a.db)
    L.db.users.update_many({"pin_phone": {"$regex": "^90000000"}}, {"$unset": {"pin_phone": ""}})
    L.people(("owner", "accounts", "partner", "sales"))
    L.db.owner_app_links.update_many({"device_id": {"$regex": "^bka5a-"}}, {"$set": {"status": "unlinked"}})
    L.key = {w: L.link(w, f"bka5a-{w}-{uuid.uuid4().hex[:4]}") for w in ("owner", "accounts", "partner", "sales")}
    L.link_id = lambda w: L.db.owner_app_links.find_one({"device_id": {"$regex": f"^bka5a-{w}-"}, "status": "linked"})[
        "id"
    ]
    L.modes = {m["code"]: m["id"] for m in L.db.payment_modes.find({"company_id": L.home, "is_active": True})}
    L.bank = L.db.bank_accounts.find_one({"company_id": L.home, "is_active": True})["id"]
    return L


def book_pairs(L, n) -> list:
    """n twin bookings made alike on the website (Owner): the same tower, price, plan, share; twin customers."""
    out = []
    for i, (fw, fa) in enumerate(twin_flats(L, n)):
        cw, ca = twin_customers(L, i)
        if "id" not in cw or "id" not in ca:  # a refused customer (shown, the pair skipped)
            print("customer refused", str(cw)[:200], str(ca)[:200], file=sys.stderr)
            continue
        p5 = int(fw["price_paise"] // 100 * 0.2 // 1000 * 1000) if i % 2 or i % 10 in (2, 8) else 0
        body = {"booking_date": BD, "plan_acceptance_mode": "In person", "price": {"p5": p5}}
        got = [L.web("/bookings", "owner", {**body, "flat_id": f["id"], "customer_id": c["id"]})
               for f, c in ((fw, cw), (fa, ca))]  # fmt: skip
        if all(g[0] == 201 for g in got):
            out.append({"w": got[0][1], "a": got[1][1], "fw": fw, "fa": fa, "cw": cw, "ca": ca, "p5": p5})
    return out


def pay_body(L, i, b, p5) -> tuple[str, dict]:
    """Scenario i on booking b: (who, body)."""
    neft = {"payment_mode_id": L.modes["NEFT_RTGS"], "bank_account_id": L.bank,
            "instrument": {"number": f"UTR{i:04d}", "date": TODAY, "bank_name": "HDFC"}}  # fmt: skip
    base = {"booking_id": b["id"], "payment_date": TODAY, "amount": 25000 + i * 1000}
    k = i % 10
    if k == 0:
        return "owner", {**base, **neft, "allocation": "auto"}
    if k == 1:
        return "accounts", {**base, **neft, "payment_mode_id": L.modes["UPI"], "payment_category": "Account"}
    if k == 2:
        return "owner", {**base, "payment_mode_id": L.modes["CASH"], "payment_category": "Cash" if p5 else "Account"}
    if k in (3, 4):
        return ("owner", "accounts")[k - 3], {**base, **neft, "payment_mode_id": L.modes["CHEQUE"]}
    if k == 5:
        return "owner", {**base, **neft, "payment_category": "Account"}
    if k == 6:
        line = next((x for x in b.get("other_charges") or [] if x.get("total_paise")), None)
        if line and i % 20 == 6:  # the GST / other-charge line (Account only)
            return "owner", {**base, **neft, "against": "OTHER_CHARGE", "other_charge_line_id": line["line_id"],
                             "payment_category": "Account", "amount": 500}  # fmt: skip
        return "owner", {**base, **neft, "payment_mode_id": L.modes["DD"], "amount": 1500}
    if k == 7:
        return "owner", {**base, **neft, "amount": b["agreement_value_paise"] // 100 * 3}
    if k == 8:
        bad = (
            {**base, "payment_mode_id": L.modes["NEFT_RTGS"]},  # no bank, no reference
            {**base, **neft, "payment_date": (date.fromisoformat(BD) - timedelta(days=2)).isoformat()},
            {**base, **neft, "payment_category": "Cash"},  # NEFT for the P5 share
            {**base, "payment_mode_id": L.modes["CASH"], "payment_category": "Account"},
        )[(i // 10) % 4]
        return "owner", bad
    return "sales", {**base, "payment_mode_id": L.modes["CASH"], "payment_category": "Cash" if p5 else "Account"}


def follow(i) -> tuple | None:
    return {
        3: ("clear", None),
        4: ("bounce", {"reason": "insufficient funds"}),
        5: ("reverse", {"reason": "wrong entry"}),
    }.get(i % 10)


MAPK = {
    "id",
    "booking_id",
    "flat_id",
    "customer_id",
    "payment_id",
    "demand_id",
    "line_id",
    "other_charge_line_id",
    "booking_number",
    "demand_number",
    "receipt_number",
    "document_number",
    "customer_phone",
    "phone",
    "customer_code",
    "member_no",
    "entity_id",
    "lead_id",
}
TWIN = {  # + snapshot_partial: the audit snapshot ran out of its time budget (a cold first call), counted apart
    "snapshot_partial",
    "flat_number",
    "unit",
    "idempotency_key",
    "receipt_seq",
    "request_id",
}  # by construction (twin flat, key, order)


def pairs_map(m: dict, a, w):
    """Twin values (ids, numbers, phones) of the app twin → the website twin's, from paired documents."""
    if isinstance(a, dict) and isinstance(w, dict):
        for k, v in a.items():
            x = w.get(k)
            if k in MAPK and isinstance(v, str) and isinstance(x, str) and v != x:
                m[v] = x
            elif isinstance(v, dict | list) and k not in ("snapshot", "flat_snapshot", "money_snapshot"):
                pairs_map(m, v, x)
    elif isinstance(a, list) and isinstance(w, list):
        for p, q in zip(a, w, strict=False):
            pairs_map(m, p, q)


def rid(x):
    """A refusal's per-call request_id (the only per-call field of an answer)."""
    if isinstance(x, dict):
        return {k: rid(v) for k, v in x.items() if k != "request_id"}
    return x


def drop(x):
    if isinstance(x, dict):
        return {k: drop(v) for k, v in x.items() if k not in TWIN}
    return [drop(v) for v in x] if isinstance(x, list) else x


def rows(L, bid, ids, since) -> dict:
    out = {n: sorted(L.db[n].find({"booking_id": bid}, {"_id": 0}), key=lambda r: json.dumps(
        [r.get("due_date"), r.get("demand_number"), r.get("entry_date"), r.get("receipt_number"), r.get("created_at"),
         r.get("entry_type"), r.get("amount_paise")], default=str)) for n in TIED}  # fmt: skip
    for n in SINCE:
        q = {"$and": [{"$or": [{"booking_id": bid}, {"entity_id": {"$in": ids}}]},
                      {"$or": [{"created_at": {"$gte": since}}, {"at": {"$gte": since}}]}]}  # fmt: skip
        out[n] = sorted(L.db[n].find(q, {"_id": 0}),
                        key=lambda r: json.dumps([r.get("action"), r.get("type"), r.get("kind")], default=str))  # fmt: skip
    out["booking"] = L.db.bookings.find_one({"id": bid}, {"_id": 0})
    return out


def settle(L, bw, ba, since):
    """Until the rows the background letter worker adds for both twins stop growing (≤ 15 s)."""
    last = None
    for _ in range(30):
        now = [L.db[n].count_documents({"booking_id": b, "created_at": {"$gte": since}})
               for b in (bw, ba) for n in ("letter_queue", "notifications", "generated_documents")]  # fmt: skip
        if now == last:
            return
        last = now
        time.sleep(0.5)


def twins(L, n=40) -> dict:
    res = {"twins": 0, "recorded": 0, "refusals_equal": 0, "followups": {}, "via_rows": 0, "differences": [],
           "kinds": {}}  # fmt: skip
    t0 = datetime.now(UTC).isoformat()
    for i, t in enumerate(book_pairs(L, n)):
        bw, ba = t["w"], t["a"]
        settle(L, bw["id"], ba["id"], t0)  # the bookings' own letters land first
        since = datetime.now(UTC).isoformat()
        who, body = pay_body(L, i, L.db.bookings.find_one({"id": bw["id"]}, {"_id": 0}), t["p5"])
        body_a = {**body, "booking_id": ba["id"]}
        if body.get("other_charge_line_id"):  # the app twin's own line (the same charge)
            lw = L.db.bookings.find_one({"id": bw["id"]})["other_charges"]
            la = L.db.bookings.find_one({"id": ba["id"]})["other_charges"]
            body_a["other_charge_line_id"] = la[[x["line_id"] for x in lw].index(body["other_charge_line_id"])][
                "line_id"
            ]
        st_w, w, _ = L.web("/payments", who, body)
        st_a, a, _ = L.app("/payments", who, body_a)
        res["twins"] += 1
        kind = f"{i % 10} {who} {st_w} {w.get('code', '')}".strip()
        res["kinds"][kind] = res["kinds"].get(kind, 0) + 1
        ans = [st_w == st_a]
        if st_w == 201:
            res["recorded"] += st_a == 201
            f = follow(i)
            if f and st_a == 201:
                path, fb = f"/payments/{w['id']}/{f[0]}", f[1]
                fw = L.web(path, who, fb or {})
                fa = L.app(f"/payments/{a['id']}/{f[0]}", who, fb or {})
                res["followups"][f[0]] = res["followups"].get(f[0], [0, 0])
                res["followups"][f[0]][0] += 1
                res["followups"][f[0]][1] += fw[0] == fa[0] == 200
                ans.append(fw[0] == fa[0])
                w, a = {"pay": w, "follow": fw[1]}, {"pay": a, "follow": fa[1]}
        else:
            res["refusals_equal"] += (
                st_a == st_w and w.get("code") == a.get("code") and w.get("detail") == a.get("detail")
            )
        settle(L, bw["id"], ba["id"], since)
        pw = [p["id"] for p in L.db.payments.find({"booking_id": bw["id"]}, {"id": 1})]
        pa = [p["id"] for p in L.db.payments.find({"booking_id": ba["id"]}, {"id": 1})]
        rw, ra = rows(L, bw["id"], [bw["id"], *pw], since), rows(L, ba["id"], [ba["id"], *pa], since)
        res["via_rows"] += strip_via(ra["audit_logs"])
        res["partial_snapshots"] = res.get("partial_snapshots", 0) + sum(
            bool(r.get("snapshot_partial")) for r in ra["audit_logs"] + rw["audit_logs"])  # fmt: skip
        m = {}
        for x, y in ((ra["booking"], rw["booking"]), (ra["payments"], rw["payments"]), (ra["demands"], rw["demands"]),
                     (t["fa"], t["fw"]), (t["ca"], t["cw"]), (a, w)):  # fmt: skip
            pairs_map(m, x, y)
        d = diffs(drop(norm({"answer": a, **ra}, m)), drop(norm({"answer": w, **rw}, {})))
        if not all(ans) or d:
            res["differences"].append({"i": i, "kind": kind, "status_equal": ans, "diff": d[:8]})
    res["PASS"] = not res["differences"] and res["twins"] >= n
    return res


def pin(L) -> dict:
    b = L.db.bookings.find_one({"company_id": L.home, "status": {"$nin": ["Cancelled"]}, "booking_date": {"$lte": BD}},
                               {"_id": 0, "id": 1})  # fmt: skip
    body = {"booking_id": b["id"], "payment_date": TODAY, "amount": 1000, "payment_mode_id": L.modes["CASH"],
            "payment_category": "Account"}  # fmt: skip
    n0 = L.db.payments.count_documents({"booking_id": b["id"]})
    lid = L.link_id("owner")
    L.db.owner_app_links.update_one({"id": lid}, {"$unset": {"pin_ok_at": ""}})
    none = L.app("/payments", "owner", body, pin=False)[:2]
    L.db.owner_app_links.update_one({"id": lid}, {"$set": {"pin_ok_at": datetime.now(UTC) - timedelta(seconds=130)}})
    old = L.app("/payments", "owner", body, pin=False)[:2]
    L.unlock("owner")
    bad = L.app("/payments", "owner", {**body, "payment_date": "2001-01-01"}, pin=False)[:2]  # spends the stamp
    after = L.app("/payments", "owner", body, pin=False)[:2]
    return {"no_stamp": [none[0], none[1].get("code")], "old_stamp": [old[0], old[1].get("code")],
            "refused_spends_it": [bad[0], bad[1].get("code"), after[0], after[1].get("code")],
            "written": L.db.payments.count_documents({"booking_id": b["id"]}) - n0}  # fmt: skip


def p5_keys(x, path="") -> set:
    out = set()
    if isinstance(x, dict):
        for k, v in x.items():
            if any(s in k.lower() for s in ("cash", "p5")):
                out.add(f"{path}.{k}")
            out |= p5_keys(v, f"{path}.{k}")
    elif isinstance(x, list):
        for v in x[:1]:
            out |= p5_keys(v, f"{path}[]")
    elif isinstance(x, str) and ("P5" in x or "Cash" in x):
        out.add(f"{path}=")
    return out


def joined(L, who, path, params) -> tuple[int, dict]:
    """The app's answer, its parts joined (next_part dropped)."""
    st, js, _ = L.call("GET", S + path, L.key[who], params=params)
    if st != 200 or "next_part" not in js:
        return st, js
    out = js
    while js.get("next_part"):
        st, js, _ = L.call("GET", S + path, L.key[who], params={**params, "part": js["next_part"]})
        out["items"] = out["items"] + js["items"]
    out.pop("next_part")
    return 200, out


def reads(L) -> dict:
    res = {"compared": 0, "equal": 0, "diffs": [], "p5_extra": [], "scope_404": []}
    pays = [p["id"] for p in L.db.payments.find({"company_id": L.home}, {"id": 1}).sort("created_at", -1).limit(30)]
    bks = [b["id"] for b in L.db.bookings.find({"company_id": L.home, "status": "Active"}, {"id": 1}).limit(5)]
    calls = [("/payments", {"page_size": 200}), ("/payments", {"page": 2, "page_size": 50, "status": "Cleared"}),
             ("/payments/summary", {}), ("/payments/demands", {"page_size": 200}), ("/payments/cheques-in-hand", {}),
             ("/payment-modes", {}), ("/bank-accounts", {})] + [(f"/payments/{p}", {}) for p in pays]  # fmt: skip
    web = {"/payment-modes": "/master/payment-modes", "/bank-accounts": "/master/bank-accounts"}
    for who in ("owner", "accounts", "sales", "partner"):
        for path, params in calls:
            sa, ja = joined(L, who, path, params)
            sw, jw, _ = L.call("GET", "/api" + web.get(path, path), L.tok[who], params=params)
            res["compared"] += 1
            if (sa, rid(ja)) == (sw, rid(jw)):
                res["equal"] += 1
            else:
                res["diffs"].append([who, path, params, sa, sw, diffs(ja, jw)[:4]])
            if extra := p5_keys(ja) - p5_keys(jw):
                res["p5_extra"].append([who, path, sorted(extra)[:5]])
        for b in bks:
            body = {"booking_id": b, "amount": 50000, "payment_mode_id": L.modes["CASH"]}
            sa, ja, _ = L.call("POST", S + "/payments/allocation-preview", L.key[who], body)
            sw, jw, _ = L.call("POST", "/api/payments/allocation-preview", L.tok[who], body)
            res["compared"] += 1
            res["equal"] += (sa, rid(ja)) == (sw, rid(jw))
            if (sa, rid(ja)) != (sw, rid(jw)):
                res["diffs"].append([who, "allocation-preview", b, sa, sw, diffs(ja, jw)[:4]])
    mine = set(L.user("partner").get("project_scope") or [])
    other = L.db.payments.find_one({"company_id": L.home, "project_id": {"$nin": list(mine)}}, {"id": 1})
    if mine and other:
        for path in (f"/payments/{other['id']}",):
            res["scope_404"].append(
                [L.call("GET", S + path, L.key["partner"])[0], L.call("GET", "/api" + path, L.tok["partner"])[0]]
            )
    res["PASS"] = (
        res["compared"] == res["equal"] and not res["p5_extra"] and all(x == [404, 404] for x in res["scope_404"])
    )
    return res


def pay1(L) -> dict:
    """PAY1 probe (website finding, not fixed): a one-project person with the clear right, another project's cheque in
    hand. The website's clear has no project check; the app's wrapper answers 404 and spends nothing."""
    L.tick("partner", add=("finance.cheque.clear", "finance.payment.view"))
    mine = list(L.user("partner").get("project_scope") or [])
    q = {"company_id": L.home, "status": "Pending", "project_id": {"$nin": mine}}
    ps = [p["id"] for p in L.db.payments.find(q, {"id": 1}).limit(2)]
    if not mine or len(ps) < 2:
        return {"skipped": "no one-project person or no other-project cheques"}
    L.unlock("partner")
    app = L.app(f"/payments/{ps[0]}/clear", "partner", {}, pin=False)
    web = L.web(f"/payments/{ps[1]}/clear", "partner", {})
    return {"app": [app[0], app[1].get("code")], "website": [web[0], web[1].get("status") or web[1].get("code")]}


def roomy(L, n) -> list:
    """The copy's n active bookings with the most Account room (agreed minus its receipts not bounced / reversed)."""
    q = {"company_id": L.home, "status": "Active", "booking_date": {"$lte": TODAY}}
    paid = {r["_id"]: r["p"] for r in L.db.payments.aggregate([
        {"$match": {"company_id": L.home, "payment_category": "Account", "status": {"$in": ["Cleared", "Pending"]}}},
        {"$group": {"_id": "$booking_id", "p": {"$sum": "$amount_paise"}}}])}  # fmt: skip
    room = [((b.get("account_agreed_paise") or 0) - paid.get(b["id"], 0), b["id"]) for b in L.db.bookings.find(q)]
    return [i for _, i in sorted(room, reverse=True)[:n]]


def pool(L, n) -> list:
    """Active bookings of the copy (dated today or before), in id order."""
    q = {"company_id": L.home, "status": "Active", "booking_date": {"$lte": TODAY}}
    return [b["id"] for b in L.db.bookings.find(q, {"id": 1}).sort("id", 1).limit(n)]


def ledger_now(L, bid) -> list:
    return norm(
        sorted(
            L.db.ledger_entries.find({"booking_id": bid}, {"_id": 0}),
            key=lambda r: json.dumps(r, default=str, sort_keys=True),
        ),
        {},
    )


def rebuilt_same(L, bids) -> list:
    """The website's own rebuild of each booking's ledger from its payments: an unchanged ledger = nothing doubled."""
    import asyncio

    import core.company_scope as cs
    from services.ledger import rebuild

    bad = []

    async def go():
        with cs.use_company(L.home, "bka5a lab"):
            for b in bids:
                before = ledger_now(L, b)
                await rebuild(b)
                if ledger_now(L, b) != before:
                    bad.append(b)

    asyncio.new_event_loop().run_until_complete(go())
    return bad


def races(L, n=100) -> dict:
    bids = pool(L, n)
    out = {"races": 0, "statuses": {}, "bad": [], "receipts_unique": True}
    for i in range(n):  # 100 races; the copy's bookings in turn (some twice)
        bid = bids[i % len(bids)]
        n0 = L.db.payments.count_documents({"booking_id": bid})
        body = {"booking_id": bid, "payment_date": TODAY, "amount": 1000, "payment_mode_id": L.modes["NEFT_RTGS"],
                "bank_account_id": L.bank, "instrument": {"number": f"RACE{i}", "date": TODAY}}  # fmt: skip
        L.unlock("owner"), L.unlock("accounts")
        bar, got = threading.Barrier(2), {}

        def go(name, fn, bar=bar, got=got):
            bar.wait()
            got[name] = fn()

        p = ([("owner", lambda b=body: L.app("/payments", "owner", b, pin=False)[:2]),
              ("accounts", lambda b=body: L.app("/payments", "accounts", b, pin=False)[:2])] if i % 2 == 0 else
             [("app", lambda b=body: L.app("/payments", "owner", b, pin=False)[:2]),
              ("web", lambda b=body: L.web("/payments", "accounts", b)[:2])])  # fmt: skip
        ts = [threading.Thread(target=go, args=x) for x in p]
        [t.start() for t in ts]
        [t.join() for t in ts]
        ok = sum(st == 201 for st, _ in got.values())
        made = L.db.payments.count_documents({"booking_id": bid}) - n0
        out["races"] += 1
        for st, js in got.values():
            k = f"{st} {js.get('code', '')}".strip()
            out["statuses"][k] = out["statuses"].get(k, 0) + 1
        if made != ok:
            out["bad"].append([bid, ok, made])
    rec = [p.get("receipt_number") for p in L.db.payments.find({"booking_id": {"$in": bids}}, {"receipt_number": 1})]
    out["receipts_unique"] = len(rec) == len(set(rec))
    out["ledger_changed_by_rebuild"] = rebuilt_same(L, bids)
    out["PASS"] = not out["bad"] and out["receipts_unique"] and not out["ledger_changed_by_rebuild"]
    return out


def replays(L) -> dict:
    bids = roomy(L, 20)
    out = {"keys": 0, "per_key": [], "statuses": {}}
    for i, bid in enumerate(bids):
        k, ans = uuid.uuid4().hex, []
        body = {"booking_id": bid, "payment_date": TODAY, "amount": 700, "payment_mode_id": L.modes["NEFT_RTGS"],
                "bank_account_id": L.bank, "instrument": {"number": f"RPL{i}", "date": TODAY}}  # fmt: skip
        n0 = L.db.payments.count_documents({"booking_id": bid})
        L.unlock("owner")
        if i % 2:
            ts = [
                threading.Thread(
                    target=lambda a=ans, b=body, k=k: a.append(L.app("/payments", "owner", b, k, pin=False)[:2])
                )
                for _ in range(10)
            ]
            [t.start() for t in ts]
            [t.join() for t in ts]
        else:
            ans = [L.app("/payments", "owner", body, k, pin=False)[:2] for _ in range(10)]
        out["keys"] += 1
        out["per_key"].append(L.db.payments.count_documents({"booking_id": bid}) - n0)
        for st, js in ans:
            kk = f"{st} {js.get('code', '')}".strip()
            out["statuses"][kk] = out["statuses"].get(kk, 0) + 1
    out["PASS"] = all(x == 1 for x in out["per_key"]) and out["keys"] == 20
    return out


def lock(L) -> dict:
    tok = L.call("POST", "/api/auth/staff/login", body={"code": L.code, "phone": L.phone["owner"], "pin": "582913"})[1][
        "access_token"
    ]
    if not L.call("GET", "/api/emergency-lock", tok)[1].get("set"):
        L.call("PUT", "/api/emergency-lock", tok,
               {"password": os.environ["OWNER_BOOTSTRAP_PASSWORD"], "lock_code": LK, "unlock_code": UL})  # fmt: skip
    bids, got = roomy(L, 11), []

    def one(bid, i):
        b = {"booking_id": bid, "payment_date": TODAY, "amount": 900, "payment_mode_id": L.modes["NEFT_RTGS"],
             "bank_account_id": L.bank, "instrument": {"number": f"LCK{i}", "date": TODAY}, "remarks": f"lock-{i}"}  # fmt: skip
        who = ("owner", "accounts")[i] if i < 2 else None
        r = L.app("/payments", who, b, pin=False) if who else L.web("/payments", "owner", b)
        got.append([bid, f"lock-{i}", r[0]])

    L.unlock("owner"), L.unlock("accounts")
    ts = [threading.Thread(target=one, args=(b, i)) for i, b in enumerate(bids[:10])]
    [t.start() for t in ts]
    time.sleep(0.15)
    L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": LK})
    [t.join() for t in ts]
    time.sleep(2)
    L.unlock("owner")
    body = {"booking_id": bids[10], "payment_date": TODAY, "amount": 800, "payment_mode_id": L.modes["NEFT_RTGS"],
            "bank_account_id": L.bank, "instrument": {"number": "LCKX", "date": TODAY}}  # fmt: skip
    st, js, _ = L.call("POST", S + "/payments", L.key["owner"], body, hdr={"Idempotency-Key": uuid.uuid4().hex})
    locked_written = L.db.payments.count_documents(
        {"booking_id": bids[10], "created_at": {"$gte": datetime.now(UTC) - timedelta(minutes=1)}}
    )
    L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": UL})
    time.sleep(3)
    whole = absent = partial = 0
    for bid, tag, _ in got:
        p = L.db.payments.find_one({"booking_id": bid, "remarks": tag}, {"_id": 0})
        if p:
            led = L.db.ledger_entries.count_documents({"booking_id": bid, "ref": p.get("receipt_number")})
            aud = L.db.audit_logs.count_documents({"entity_id": p["id"], "action": "payment.post"})
            whole += bool(p.get("receipt_number") and led and aud)
            partial += not (p.get("receipt_number") and led and aud)
        else:
            absent += 1
    return {"locked": [st, js.get("code")], "locked_written": locked_written,
            "in_flight": {"sent": len(got), "whole": whole, "absent": absent, "partial": partial},
            "statuses": sorted(s for *_, s in got)}  # fmt: skip


def gap_check(L, since) -> dict:
    """Q-1502: receipt / P5 receipt numbers made in this run (website and app, refusals mixed in): unique, no gap."""
    made, every = {}, {}
    for p in L.db.payments.find({"company_id": L.home}, {"receipt_number": 1, "document_number": 1, "created_at": 1}):
        for k in ("receipt_number", "document_number"):
            v = p.get(k)
            if isinstance(v, str) and "-" in v or isinstance(v, str) and "/" in v:
                pre, _, num = v.replace("/", "-").rpartition("-")
                if num.isdigit():
                    every.setdefault(pre, []).append(int(num))
                    if str(p.get("created_at")) >= since:
                        made.setdefault(pre, []).append(int(num))
    out = {}
    for pre, v in made.items():
        lo, hi = min(v), max(v)
        inside = [x for x in every[pre] if lo <= x <= hi]
        out[pre] = {"made": len(v), "first": lo, "last": hi, "unique": len(set(inside)) == len(inside),
                    "gaps": sorted(set(range(lo, hi + 1)) - set(inside))[:10]}  # fmt: skip
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--part", required=True, choices=["twins", "races"])
    ap.add_argument("--n", type=int, default=40)
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)
    L = setup(a)
    t0, since, out = time.time(), datetime.now(UTC).isoformat(), {}
    if a.part == "twins":
        out["pin"] = pin(L)
        out["twins"] = twins(L, a.n)
        out["reads"] = reads(L)
        out["pay1"] = pay1(L)
    else:
        out["races"] = races(L)
        out["replays"] = replays(L)
        out["lock"] = lock(L)
    out["gap"] = gap_check(L, since)
    out["seconds"] = round(time.time() - t0)
    Path(a.out).write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({k: (v if k not in ("twins", "reads") else {x: y for x, y in v.items() if x not in ("differences", "diffs")})
                      for k, v in out.items()}, default=str)[:4000])  # fmt: skip


if __name__ == "__main__":
    main()
