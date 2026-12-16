"""phase-bkal1 (BKA-LIFE L1) lab on one fresh BKA3a copy per part: lifecycle twins (+ refunds), cancel races + replays,
the P5 scan + the refusals (JRN-1021), the lock (JRN-1028) and the gap check (Q-1572) after every part. Website twin
(Owner on /api/bookings/...) vs app twin (the same person on the owner-app wrapper), on twin bookings made alike on the
website. Reuses the BKA5a lab helpers.
python tools/lab/bkal1_lab.py --base URL --db DB --out OUT --part twins|races|p5|lock [--n 52]"""

import argparse
import json
import os
import sys
import threading
import time
import uuid
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

from bka3c_lab import PIN, twin_customers, twin_flats
from bka5a_lab import (
    BD,
    LK,
    MAPK,
    TODAY,
    UL,
    S,
    book_pairs,
    diffs,
    drop,
    gap_check,
    joined,
    norm,
    p5_keys,
    pairs_map,
    rid,
    rows,
    settle,
    setup,
    strip_via,
)
from oa2_common import V1, wait

SIGNED = (date.today() - timedelta(days=5)).isoformat()
KINDS = ("signed", "correct", "demand", "cancel")
MAPK |= {"refund_number", "refund_id"}
SERIES = (("bookings", "booking_number"), ("customers", "customer_code"), ("demands", "demand_number"),
          ("refunds", "refund_number"), ("payments", "receipt_number"))  # fmt: skip


def act(L, kind, bid, b, refuse) -> list[tuple[str, str, dict]]:
    """The calls of one twin (path, person, body); `refuse` makes it one the website refuses."""
    who = "sales" if refuse and kind in ("signed", "demand") else "owner"
    if kind == "signed":
        return [(f"/bookings/{bid}/agreement-signed", who, {"mode": "In person", "signed_on": SIGNED})]
    if kind == "correct":
        first = [(f"/bookings/{bid}/agreement-signed", "owner", {"mode": "Email", "signed_on": SIGNED})]
        fix = {"signed_on": (date.today() - timedelta(days=3)).isoformat(), "reason": "date fixed"}
        return ([] if refuse else first) + [(f"/bookings/{bid}/agreement-signed/correct", "owner", fix)]
    if kind == "demand":
        lines = [x for x in b.get("other_charges") or [] if not x.get("demanded_at")] or b.get("other_charges") or [{}]
        return [(f"/bookings/{bid}/other-charges/demand", who, {"line_id": lines[0].get("line_id", "no-such-line")})]
    one = (f"/bookings/{bid}/cancel", who, {"reason": "lab cancel", "refund": 0})
    return [one, one] if refuse else [one]  # a second cancel: the website refuses BOOKING_NOT_ACTIVE


def rule(L, r):
    """Every lab project's billing rule, set on the website (PATCH /api/projects): it applies to new bookings only."""
    for pid in L.db.projects.distinct("id", {"company_id": L.home}):
        while True:
            st, js, resp = L.call("PATCH", f"/api/projects/{pid}", L.tok["owner"], {"billing_rule": r})
            if not wait(resp):  # 429: wait the Retry-After
                break
        assert st == 200, (pid, st, str(js)[:300])


def enough(L, n) -> list:
    """book_pairs until n pairs exist: the website's customer-create limit (120 / 60 s) skips some; wait it out and top up."""
    out = book_pairs(L, n)
    for _ in range(6):
        if len(out) >= n:
            break
        time.sleep(61)
        more = book_pairs(L, n - len(out))
        if not more:  # no twin flats left (not the rate limit)
            break
        out += more
    return out


def undemanded(L, t) -> bool:
    return all(any(not x.get("demanded_at") for x in (L.db.bookings.find_one({"id": t[k]["id"]}) or {}).get("other_charges") or [])
               for k in ("w", "a"))  # fmt: skip


def lab_plan(L, block_id) -> str | None:
    """The website's own way to an undemanded GST line: Masters -> Tower payment plans (POST /api/tower-payment-plans), a
    plan with nothing due at booking — 100 % on the tower's last stage (not done yet). A booking on it raises 0 %, so its
    'stage' GST line stays undemanded; the Owner can then demand it by hand (the route under test)."""
    blk = L.db.blocks.find_one({"id": block_id}, {"_id": 0})
    sp = L.db.construction_stage_plans.find_one({"block_id": block_id, "is_active": True}, {"_id": 0})
    if not sp or not sp.get("stage_ids"):
        return None
    name = "Lab: all on the last stage"
    have = L.db.payment_plans.find_one({"block_id": block_id, "name": name, "is_active": True}, {"_id": 0, "id": 1})
    if have:
        return have["id"]
    body = {"project_id": blk["project_id"], "plans": [{"block_id": block_id, "name": name,
            "rows": [{"stage_id": sp["stage_ids"][-1], "percent": 100, "due_when": "stage"}]}]}  # fmt: skip
    st, js, _ = L.call("POST", "/api/tower-payment-plans", L.tok["owner"], body)
    if st != 201:
        print("plan refused", block_id, st, str(js)[:200], file=sys.stderr)
        return None
    return (
        L.db.payment_plans.find_one({"block_id": block_id, "name": name, "is_active": True}, {"_id": 0, "id": 1}) or {}
    ).get("id")


def demand_pairs(L, n) -> list:
    """Twin bookings on lab_plan towers (both twins on the same new plan): real demands of an undemanded GST line."""
    plans, out = {}, []
    for i, (fw, fa) in enumerate(twin_flats(L, 400)):
        if sum(undemanded(L, t) for t in out) >= n or len(out) >= 3 * n:
            break
        if fw["block_id"] not in plans:
            plans[fw["block_id"]] = lab_plan(L, fw["block_id"])
        if not plans[fw["block_id"]]:
            continue
        cw, ca = twin_customers(L, 100 + i)
        if "id" not in cw or "id" not in ca:
            time.sleep(61)  # the website's customer limit
            continue
        body = {
            "booking_date": BD,
            "plan_acceptance_mode": "In person",
            "price": {"p5": 0},
            "payment_plan_id": plans[fw["block_id"]],
        }
        got = [
            L.web("/bookings", "owner", {**body, "flat_id": f["id"], "customer_id": c["id"]})
            for f, c in ((fw, cw), (fa, ca))
        ]
        if all(g[0] == 201 for g in got):
            out.append({"w": got[0][1], "a": got[1][1], "fw": fw, "fa": fa, "cw": cw, "ca": ca, "p5": 0})
        else:
            print("booking refused", [g[0] for g in got], str(got[0][1])[:200], file=sys.stderr)
    return out


def pairs(L, n) -> list:
    """(pair, kind, refuse). Half proportional (the old agreement-signed action can mark them), half p5_first (it refuses,
    REQ-535); other-charges demand also on demand_pairs (undemanded GST lines: real demands) — the rest are refusals."""
    rule(L, "p5_first")
    dem = demand_pairs(L, 12)  # first: they need the plan towers' flats
    rule(L, "proportional")
    out = enough(L, n // 2)
    rule(L, "p5_first")
    out += enough(L, n - n // 2)
    base = [(t, KINDS[i % 4], i % 12 >= 8) for i, t in enumerate(out)]
    return base + [(t, "demand", False) for t in dem]


def twins(L, n) -> dict:
    res = {"twins": 0, "by_route": {}, "refusals_equal": 0, "via_rows": 0, "differences": []}
    t0 = datetime.now(UTC).isoformat()
    for i, (t, kind, refuse) in enumerate(pairs(L, n)):
        bw, ba = t["w"], t["a"]
        if kind == "cancel" and (i // 4) % 2 == 0:  # money received first: the cancel makes a refund (RF number)
            for x in (bw, ba):
                assert pay(L, x["id"], f"pre-cancel-{i}")[0] == 201
        settle(L, bw["id"], ba["id"], t0)
        since = datetime.now(UTC).isoformat()
        b_w, b_a = (L.db.bookings.find_one({"id": x["id"]}, {"_id": 0}) for x in (bw, ba))
        calls_w, calls_a = act(L, kind, bw["id"], b_w, refuse), act(L, kind, ba["id"], b_a, refuse)
        if kind == "demand":  # the app twin's own line (the same charge)
            calls_a[0][2]["line_id"] = act(L, kind, ba["id"], b_a, refuse)[0][2]["line_id"]
        ans, w, a = [], {}, {}
        for (pw, who, body), (pa, _, body_a) in zip(calls_w, calls_a, strict=True):
            sw, w, _ = L.web(pw, who, body)
            sa, a, _ = L.app(pa, who, body_a)
            ans.append(sw == sa)
            route = pw.split("/", 3)[3]
            r = res["by_route"].setdefault(route, {"twins": 0, "ok": 0, "refused": 0})
            r["twins"] += 1
            r["ok" if sw < 400 else "refused"] += 1
            if sw >= 400:
                r.setdefault("samples", {}).setdefault(f"{who}:{sw}:{w.get('code')}", str(w.get("detail"))[:120])
            if sw >= 400:
                res["refusals_equal"] += (
                    sw == sa and w.get("code") == a.get("code") and w.get("detail") == a.get("detail")
                )
        res["twins"] += 1
        settle(L, bw["id"], ba["id"], since)
        rw, ra = rows(L, bw["id"], [bw["id"]], since), rows(L, ba["id"], [ba["id"]], since)
        res["via_rows"] += strip_via(ra["audit_logs"])
        m = {}
        for r_, b_ in ((ra, ba), (rw, bw)):
            r_["refunds"] = list(L.db.refunds.find({"booking_id": b_["id"]}, {"_id": 0}))
        res["refunds"] = res.get("refunds", 0) + len(rw["refunds"])
        for x, y in ((ra["booking"], rw["booking"]), (ra["demands"], rw["demands"]), (ra["ledger_entries"], rw["ledger_entries"]),
                     (ra["payments"], rw["payments"]), (ra["refunds"], rw["refunds"]),
                     (ra["generated_documents"], rw["generated_documents"]),
                     (t["fa"], t["fw"]), (t["ca"], t["cw"]), (a, w)):  # fmt: skip
            pairs_map(m, x, y)
        fl = [L.db.flats.find_one({"id": x["flat_id"]}, {"_id": 0, "status": 1, "booking_id": 1}) for x in (b_a, b_w)]
        pairs_map(m, fl[0], fl[1])
        d = diffs(drop(norm({"answer": a, "flat": fl[0], **ra}, m)), drop(norm({"answer": w, "flat": fl[1], **rw}, {})))
        if not all(ans) or d:
            res["differences"].append({"i": i, "kind": kind, "refuse": refuse, "status_equal": ans, "diff": d[:8]})
    res["PASS"] = (
        not res["differences"]
        and len(res["by_route"]) == 4
        and all(r["twins"] >= 10 and r["refused"] >= 2 for r in res["by_route"].values())
        and all(r["ok"] >= 3 for r in res["by_route"].values())
        and res["by_route"]["other-charges/demand"]["ok"] >= 10
        and res["refunds"] >= 3
    )
    return res


def pay(L, bid, tag, amount=10000):
    """A cleared NEFT receipt on the website (Owner)."""
    body = {"booking_id": bid, "payment_date": TODAY, "amount": amount, "payment_mode_id": L.modes["NEFT_RTGS"],
            "bank_account_id": L.bank, "instrument": {"number": tag[-20:], "date": TODAY}, "remarks": tag}  # fmt: skip
    return L.web("/payments", "owner", body)[:2]


WRITES = (  # (route, right, body)
    ("cancel", "sales.booking.cancel", {"reason": "lab cancel", "refund": 0}),
    ("agreement-signed", "sales.booking.create", {"mode": "In person", "signed_on": SIGNED}),
    ("agreement-signed/correct", "sales.booking.create", {"signed_on": SIGNED, "reason": "date fixed"}),
    ("other-charges/demand", "finance.demand.create", {"line_id": "x"}),
)


def state(L, bid) -> str:
    """Everything an L1 write touches for one booking (a change = a write)."""
    b = L.db.bookings.find_one({"id": bid}, {"_id": 0})
    f = L.db.flats.find_one({"id": b["flat_id"]}, {"_id": 0, "status": 1, "booking_id": 1, "version": 1})
    n = {c: L.db[c].count_documents({"booking_id": bid}) for c in ("demands", "ledger_entries", "refunds", "payments",
                                                                    "generated_documents", "letter_queue", "notifications")}  # fmt: skip
    n["audit"] = sorted(r.get("action", "") for r in L.db.audit_logs.find({"entity_id": bid}, {"action": 1}))
    n["docs"] = sorted(str(r.get("type")) for r in L.db.generated_documents.find({"booking_id": bid}))
    return json.dumps([b, f, n], default=str, sort_keys=True)


def quiet(L, bids, secs=8, cap=120) -> None:
    """Until no row of these bookings changes for `secs` (the booking's own background letters and documents)."""
    last, still, t = None, 0, time.time()
    while still < secs and time.time() - t < cap:
        now = [state(L, b) for b in bids]
        still = still + 1 if now == last else 0
        last = now
        time.sleep(1)


def deny(L) -> dict:
    """JRN-1021 on every L1 write: no PIN stamp / a 130 s one -> 401; Sales without the route's right -> the website's
    403; a one-project person on another project's booking -> the website's own refusal (404; correct: its owner/admin
    403 comes first); nothing written by any of them."""
    res = {"rows": [], "written": 0}
    mine = set(L.user("partner").get("project_scope") or [])
    pairs_ = enough(L, 2)
    own, other = pairs_[0]["a"]["id"], pairs_[1]["a"]["id"]
    quiet(L, [own, other])  # the bookings' own letters and documents land first (not writes of these calls)
    outside = L.db.bookings.find_one({"company_id": L.home, "status": "Active", "project_id": {"$nin": list(mine)}},
                                     {"_id": 0, "id": 1})["id"]  # fmt: skip
    lid = L.link_id("owner")
    for route, right, body in WRITES:
        b = L.db.bookings.find_one({"id": own}, {"_id": 0})
        body = (
            {**body, "line_id": (b.get("other_charges") or [{}])[0].get("line_id", "x")} if "line_id" in body else body
        )
        before = {x: state(L, x) for x in (own, other, outside)}
        L.db.owner_app_links.update_one({"id": lid}, {"$unset": {"pin_ok_at": ""}})
        none = L.app(f"/bookings/{own}/{route}", "owner", body, pin=False)[:2]
        L.db.owner_app_links.update_one(
            {"id": lid}, {"$set": {"pin_ok_at": datetime.now(UTC) - timedelta(seconds=130)}}
        )
        old = L.app(f"/bookings/{own}/{route}", "owner", body, pin=False)[:2]
        L.tick("sales", drop=(right,))
        sw, w, _ = L.web(f"/bookings/{other}/{route}", "sales", body)
        sa, a, _ = L.app(f"/bookings/{other}/{route}", "sales", body)
        L.tick("sales", add=(right,))
        pw, pjw, _ = L.web(f"/bookings/{outside}/{route}", "partner", body)
        pa, pja, _ = L.app(f"/bookings/{outside}/{route}", "partner", body)
        changed = [[x, s0, state(L, x)] for x, s0 in before.items() if state(L, x) != s0]
        row = {"route": route, "no_pin": [none[0], none[1].get("code")], "old_pin": [old[0], old[1].get("code")],
               "sales_no_right": [sw, sa, w.get("code") == a.get("code") and w.get("detail") == a.get("detail")],
               "other_project": [pw, pa, pjw.get("code") == pja.get("code") and pjw.get("detail") == pja.get("detail")],
               "written": len(changed), "changed": changed}  # fmt: skip
        res["rows"].append(row)
        res["written"] += len(changed)
    res["PASS"] = res["written"] == 0 and all(
        r["no_pin"] == [401, "PIN_REQUIRED"] and r["old_pin"] == [401, "PIN_REQUIRED"]
        and r["sales_no_right"][:2] == [403, 403] and r["sales_no_right"][2]
        and r["other_project"][0] == r["other_project"][1] and r["other_project"][2]
        and (r["route"] != "cancel" or r["other_project"][0] == 404)
        for r in res["rows"])  # fmt: skip
    return res


def lock(L) -> dict:
    """JRN-1028 / REQ-1625/1626: 10 cancels in flight (3 app phones, the Owner's maximum, + 7 website) while the company
    locks -> each whole or none; then every L1 write on the app answers 409 and writes nothing."""
    tok = L.call("POST", "/api/auth/staff/login", body={"code": L.code, "phone": L.phone["owner"], "pin": PIN})[1][
        "access_token"
    ]
    if not L.call("GET", "/api/emergency-lock", tok)[1].get("set"):
        L.call("PUT", "/api/emergency-lock", tok,
               {"password": os.environ["OWNER_BOOTSTRAP_PASSWORD"], "lock_code": LK, "unlock_code": UL})  # fmt: skip
    ts_ = enough(L, 11)
    bids, got = [t["a"]["id"] for t in ts_[:10]], []
    for i, bid in enumerate(bids):
        assert pay(L, bid, f"lock-pre-{i}")[0] == 201  # a refund row is part of the whole cancel
    me, mine_ = L.user("owner")["id"], L.link_id("owner")
    L.db.owner_app_links.update_many(
        {"user_id": me, "id": {"$ne": mine_}, "status": {"$in": ["approved", "linked"]}},
        {"$set": {"status": "unlinked"}},
    )
    keys = [L.key["owner"]] + [
        L.link("owner", f"bkal1-lock{j}-{uuid.uuid4().hex[:4]}") for j in range(2)
    ]  # 3 phones (max)
    body = {"reason": "lock cancel", "refund": 0}
    for k in keys:
        L.call("POST", V1 + "/unlock", k, {"pin": PIN})

    def one(bid, i):
        hdr = {"Idempotency-Key": uuid.uuid4().hex}
        r = L.call("POST", f"{S}/bookings/{bid}/cancel", keys[i], dict(body), hdr=hdr) if i < 3 else L.web(
            f"/bookings/{bid}/cancel", "owner", dict(body))  # fmt: skip
        got.append([bid, "app" if i < 3 else "web", r[0], r[1].get("code") if isinstance(r[1], dict) else None])

    th = [threading.Thread(target=one, args=(bid, i)) for i, bid in enumerate(bids)]
    [t.start() for t in th]
    time.sleep(0.15)
    L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": LK})
    [t.join() for t in th]
    time.sleep(2)
    probe = ts_[10]["a"]["id"]
    before, locked = state(L, probe), []
    for route, _, wb in WRITES:
        L.call("POST", V1 + "/unlock", keys[0], {"pin": PIN})
        st, js, _ = L.call(
            "POST", f"{S}/bookings/{probe}/{route}", keys[0], wb, hdr={"Idempotency-Key": uuid.uuid4().hex}
        )
        locked.append([route, st, js.get("code") if isinstance(js, dict) else None])
    locked_written = int(state(L, probe) != before)
    L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": UL})
    time.sleep(3)
    whole = none = partial = 0
    for bid in bids:
        b = L.db.bookings.find_one({"id": bid}, {"_id": 0})
        f = L.db.flats.find_one({"id": b["flat_id"]}, {"_id": 0})
        parts = [b["status"] == "Cancelled", f.get("booking_id") != bid,
                 L.db.refunds.count_documents({"booking_id": bid}) == 1,
                 L.db.audit_logs.count_documents({"entity_id": bid, "action": "booking.cancel"}) == 1]  # fmt: skip
        whole += all(parts)
        none += not any(parts)
        partial += any(parts) and not all(parts)
    res = {"in_flight": {"sent": len(got), "whole": whole, "none": none, "partial": partial},
           "statuses": sorted(str(x[1:]) for x in got), "locked": locked, "locked_written": locked_written,
           "owner_links_linked": L.db.owner_app_links.count_documents({"device_id": {"$regex": "^bkal1-lock"}, "status": "linked"})}  # fmt: skip
    res["PASS"] = partial == 0 and whole + none == 10 and locked_written == 0 and all(x[1] == 409 for x in locked)
    return res


def when(x) -> datetime | None:
    if isinstance(x, str):
        x = datetime.fromisoformat(x)
    if isinstance(x, datetime):
        return x if x.tzinfo else x.replace(tzinfo=UTC)
    return None


def gaps(L, since: str) -> dict:
    """Q-1572 (the BK3 series): booking, customer, demand, refund and receipt numbers made in this part, per prefix:
    unique and no gap among every number of the company in [first, last]."""
    t0, out = when(since), {}
    for coll, field in SERIES:
        every, made = {}, {}
        q = {"company_id": L.home, field: {"$type": "string"}}
        if coll == "refunds":  # a Mixed payout's Cash / Account children carry the parent's RF number (BK 3G)
            q["parent_refund_id"] = None
        for r in L.db[coll].find(q, {field: 1, "created_at": 1, "requested_at": 1}):
            pre, _, num = r[field].replace("/", "-").rpartition("-")
            if not num.isdigit():
                continue
            every.setdefault(pre, []).append(int(num))
            if (when(r.get("created_at") or r.get("requested_at")) or t0) > t0:  # waivers: requested_at
                made.setdefault(pre, []).append(int(num))
        for pre, v in made.items():
            lo, hi = min(v), max(v)
            inside = [x for x in every[pre] if lo <= x <= hi]
            out[f"{coll}:{pre}"] = {"made": len(v), "first": lo, "last": hi, "unique": len(set(inside)) == len(inside),
                                    "gaps": sorted(set(range(lo, hi + 1)) - set(inside))[:10]}  # fmt: skip
    ok = all(x["unique"] and not x["gaps"] for x in out.values())
    return {"series": out, "made": sum(x["made"] for x in out.values()), "PASS": ok and bool(out)}


def races(L, n=50) -> dict:
    """Cancel: n phone/phone and n phone/website races on fresh bookings + 100 replays of stored answers."""
    res = {"phone_phone": 0, "phone_web": 0, "double": 0, "replays": 0, "replay_bad": 0}
    pairs = enough(L, n)
    body = {"reason": "race cancel", "refund": 0}
    for t in pairs:
        for bid, mode in ((t["w"]["id"], "phone_web"), (t["a"]["id"], "phone_phone")):
            out = []
            calls = [lambda bid=bid, out=out: out.append(L.app(f"/bookings/{bid}/cancel", "owner", dict(body))[0])]
            calls.append(
                calls[0]
                if mode == "phone_phone"
                else lambda bid=bid, out=out: out.append(L.web(f"/bookings/{bid}/cancel", "owner", dict(body))[0])
            )
            th = [threading.Thread(target=c) for c in calls]
            [x.start() for x in th]
            [x.join() for x in th]
            res[mode] += 1
            cancels = L.db.audit_logs.count_documents({"entity_id": bid, "action": {"$regex": "cancel"}})
            res["double"] += out.count(200) > 1 or cancels > 1
    for t in enough(L, 10):
        bid, k = t["a"]["id"], uuid.uuid4().hex
        first = L.app(f"/bookings/{bid}/cancel", "owner", dict(body), k)[:2]
        for _ in range(10):
            again = L.app(f"/bookings/{bid}/cancel", "owner", dict(body), k, pin=False)[:2]
            res["replays"] += 1
            res["replay_bad"] += again != first
    res["PASS"] = res["double"] == 0 and res["replay_bad"] == 0 and min(res["phone_phone"], res["phone_web"]) >= n
    res["PASS"] = res["PASS"] and res["replays"] >= 100
    return res


def whole(L, who, path) -> tuple[int, dict]:
    """The app's booking read with its demand / payment parts joined (next_part dropped)."""
    st, js, _ = L.call("GET", S + path, L.key[who])
    out = js
    while st == 200 and js.get("next_part"):
        st, js, _ = L.call("GET", S + path, L.key[who], params={"part": js["next_part"]})
        for k in ("demands", "payments"):
            out[k] = out.get(k, []) + js.get(k, [])
    if isinstance(out, dict):
        out.pop("next_part", None)
    return st, out


def p5(L) -> dict:
    """The new reads + the booking read (its agreement_revisions, ruling 1) for Owner, Accounts (no P5), Sales and a
    one-project person: the app answer equals the website's, and shows no P5 key the website doesn't."""
    res = {"checked": 0, "equal": 0, "with_revisions": 0, "extra": [], "unequal": []}
    q = {"company_id": L.home, "status": "Active"}
    bids = [b["id"] for b in L.db.bookings.find(q, {"id": 1}).limit(12)]
    bids += [b["id"] for b in L.db.bookings.find({**q, "agreement_revisions.0": {"$exists": True}}, {"id": 1}).limit(6)]
    for who in ("owner", "accounts", "sales", "partner"):
        for bid in bids:
            for path in (f"/bookings/{bid}/cancellation-preview", f"/bookings/{bid}/agreement", f"/bookings/{bid}"):
                sw, w = L.call("GET", "/api" + path, L.tok[who])[:2]
                sa, a = whole(L, who, path) if path == f"/bookings/{bid}" else joined(L, who, path, {})
                res["checked"] += 1
                same = sa == sw and (sa != 200 or rid(a) == rid(w))
                res["equal"] += same
                res["with_revisions"] += sa == 200 and bool(a.get("agreement_revisions")) and same
                extra = p5_keys(a) - p5_keys(w) if sa == 200 else set()
                if extra:
                    res["extra"].append([who, path, sorted(extra)[:5]])
                if not same:
                    res["unequal"].append([who, path, sw, sa, diffs(a, w)[:4] if sa == sw == 200 else None])
    res["PASS"] = not res["extra"] and not res["unequal"]
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=52)
    ap.add_argument("--part", choices=("twins", "races", "p5", "lock"), default="twins")
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)
    L = setup(a)
    since = datetime.now(UTC).isoformat()
    parts = {"twins": lambda: twins(L, a.n), "races": lambda: races(L), "p5": lambda: {"p5": p5(L), "deny": deny(L)},
             "lock": lambda: lock(L)}  # fmt: skip
    out = parts[a.part]()
    if a.part == "p5":
        out["PASS"] = out["p5"]["PASS"] and out["deny"]["PASS"]
    out = {a.part: out, "gaps": gaps(L, since), "receipts": gap_check(L, since)}
    out["PASS"] = out[a.part]["PASS"] and out["gaps"]["PASS"]
    Path(a.out).write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({k: (v.get("PASS") if isinstance(v, dict) else v) for k, v in out.items()}))


if __name__ == "__main__":
    main()
