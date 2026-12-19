"""phase-bkal3 (BKA-LIFE L3) lab, each part on one fresh BKA3a copy — twins (transfer, swap, complete, refund pay; with
refusals), races + replays (refund pay, transfer, complete), the P5 scan on the refund reads + the refusals (JRN-1021),
the lock mid-transfer (JRN-1028) and the gap check (refund numbers too) after every part. Website twin vs app twin on
twin bookings made alike on the website. Reuses the L1/L2/BKA5a helpers.
python tools/lab/bkal3_lab.py --base URL --db DB --out OUT --part twins|races|p5|lock [--n 60]"""

import argparse
import json
import os
import sys
import threading
import time
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

import bkal1_lab as L1
from bka3c_lab import PIN, twin_flats
from bka5a_lab import (
    BD,
    MAPK,
    TODAY,
    S,
    diffs,
    drop,
    gap_check,
    norm,
    p5_keys,
    pairs_map,
    rid,
    rows,
    settle,
    setup,
    strip_via,
    twin_customers,
)
from bkal1_lab import enough, gaps, pay
from bkal2_lab import LK, UL, billed, due, phones, state
from oa2_common import V1, wait

MAPK |= {"refund_number", "refund_id", "new_flat_id", "old_flat_id", "flat_id", "other_booking_id"}
KINDS = ("transfer", "swap", "complete", "refund_pay")
ROUTE = {"transfer": "/bookings/{b}/transfer", "swap": "/bookings/{b}/swap", "complete": "/bookings/{b}/complete",
         "refund_pay": "/refunds/{b}/pay"}  # fmt: skip


def send(L, via, kind, target, body, key=None) -> tuple[int, dict]:
    path = ROUTE[kind].format(b=target)
    if via == "web":
        return L.web(path, "owner", body)[:2]
    if key is None:
        return L.app(path, "owner", body)[:2]
    while True:  # a given phone: a fresh stamp, then the call; 429 waits its Retry-After, as the app
        L.call("POST", V1 + "/unlock", key, {"pin": PIN})
        st, js, r = L.call("POST", S + path, key, body, hdr={"Idempotency-Key": uuid.uuid4().hex})
        if not wait(r):
            return st, js


def refund_of(L, bid, tag=None) -> str | None:
    """Money received, then the website cancel: the refund due (its RF number)."""
    if (
        pay(L, bid, tag or f"l3-{bid[:6]}")[0] != 201
        or L.web(f"/bookings/{bid}/cancel", "owner", {"reason": "lab", "deduction": 0})[0] != 200
    ):
        return None
    r = L.db.refunds.find_one({"booking_id": bid, "parent_refund_id": None}, {"id": 1})
    return r and r["id"]


def pay_body(L, bad=False, ref=None) -> dict:
    return {"paid_date": TODAY, "mode": "NO_SUCH_MODE" if bad else "NEFT_RTGS", "bank_account_id": L.bank,
            "reference": ref or uuid.uuid4().hex[:10]}  # fmt: skip


def done_tower(L, block_id) -> None:
    """Every milestone of the tower completed on the website (the dues engine raises every stage: 100 %)."""
    ms = L.call("GET", f"/api/blocks/{block_id}/milestones", L.tok["owner"])[1]
    for m in sorted(ms["milestones"], key=lambda m: m["seq"]):
        if not m.get("completed_on"):
            L.web(f"/blocks/{block_id}/milestones/{m['seq']}/complete", "owner", {"completed_on": TODAY})


def paid_up(L, bid, tag="full") -> dict:
    """Every due cleared on the website: the Account bucket, the Cash bucket, then the other charges (auto)."""
    for j in range(5):
        s = (L.db.bookings.find_one({"id": bid}, {"summary": 1}) or {}).get("summary") or {}
        step = next(((c, s.get(k, 0)) for c, k in (("Account", "account_due_paise"), ("Cash", "cash_due_paise"),
                                                    (None, "other_charges_due_paise")) if s.get(k, 0) > 0), None)  # fmt: skip
        if step is None:
            return s
        body = {"booking_id": bid, "payment_date": TODAY, "amount": -(-step[1] // 100),
                "payment_mode_id": L.modes["NEFT_RTGS"], "bank_account_id": L.bank,
                "instrument": {"number": f"{tag}-{j}", "date": TODAY}, "remarks": f"{tag}-{j}"}  # fmt: skip
        body |= {"payment_category": step[0]} if step[0] else {"allocation": "auto"}
        if step[0] == "Cash":  # P5 money: the cash mode only
            body = {k: v for k, v in body.items() if k not in ("bank_account_id", "instrument")} | {
                "payment_mode_id": L.modes["CASH"]
            }
        st, js = L.web("/payments", "owner", body)[:2]
        if st != 201:
            return {"refused": [st, str(js)[:200]], **s}
    return s


def prepare(L, kind, refuse, t, spare, i) -> dict | None:
    """The website's own steps (the same on both twins) -> {"w": (target, body), "a": (target, body), "fl": pairs}."""
    bw, ba = t["w"]["id"], t["a"]["id"]
    fl = [(t["fa"], t["fw"])]
    if kind == "transfer":
        fw, fa = (t["fw"], t["fa"]) if refuse else spare.pop()  # refused: its own flat (SAME_FLAT)
        fl.append((fa, fw))
        body = {"reason": "lab move", "price_handling": "keep_agreement"}
        return {"w": (bw, {**body, "new_flat_id": fw["id"]}), "a": (ba, {**body, "new_flat_id": fa["id"]}), "fl": fl}
    if kind == "swap":
        o = t["other"]
        fl.append((o["fa"], o["fw"]))
        ow, oa = (bw, ba) if refuse else (o["w"]["id"], o["a"]["id"])  # refused: with itself
        return {"w": (bw, {"other_booking_id": ow, "reason": "lab swap"}),
                "a": (ba, {"other_booking_id": oa, "reason": "lab swap"}), "fl": fl}  # fmt: skip
    if kind == "complete":
        if not refuse:  # on the done tower, paid up; refused: another tower (HANDOVER_BLOCKED)
            probe = [paid_up(L, b, f"full{i}") for b in (bw, ba)]
            return {"w": (bw, {}), "a": (ba, {}), "fl": fl, "probe": probe}
        return {"w": (bw, {}), "a": (ba, {}), "fl": fl}
    rw, ra = refund_of(L, bw, f"l3-{i}"), refund_of(L, ba, f"l3-{i}")
    if not (rw and ra):
        return None
    return {"w": (rw, pay_body(L, refuse, f"RF{i}")), "a": (ra, pay_body(L, refuse, f"RF{i}")), "fl": fl}


def snapshot(L, bid, since, extra, flats, before=None) -> dict:
    r = rows(L, bid, [bid, *extra], since)
    r["refunds"] = list(L.db.refunds.find({"booking_id": bid}, {"_id": 0}).sort("created_at", 1))
    now = [L.db.flats.find_one({"id": f["id"]}, {"_id": 0}) for f in flats]
    r["flats"] = [
        {k: n.get(k) for k in sorted({*n, *o}) if n.get(k) != o.get(k)} for n, o in zip(now, before or now, strict=True)
    ]  # the change only
    r["others"] = [L.db.bookings.find_one({"id": x}, {"_id": 0}) for x in extra]
    return r


def plan_of(ps, done) -> list:
    """10+ twins a route. Complete: 9 paid pairs on the done tower + 3 elsewhere. The rest of the pairs serve, in turn,
    swap (two pairs of one project), then transfer, then refund pay (each compared on its own; a pair moves on)."""
    home = [t for t in ps if t["w"]["block_id"] == done][:9]
    rest = [t for t in ps if t not in home]
    plan = [("complete", False, t) for t in home] + [("complete", True, t) for t in rest[-3:]]
    rest, swaps, left = rest[:-3], [], rest[:-3]
    while left and len(swaps) < 12:
        t = left.pop(0)
        if len(swaps) % 4 == 3:  # every 4th refused: with itself
            swaps.append(("swap", True, {**t, "other": t}))
            continue
        o = next((o for o in left if o["w"]["project_id"] == t["w"]["project_id"]), None)
        if o is not None:
            left.remove(o)
            swaps.append(("swap", False, {**t, "other": o}))
    plan += swaps
    plan += [("transfer", j % 4 == 3, t) for j, t in enumerate(rest[:12])]
    plan += [("refund_pay", j % 4 == 3, t) for j, t in enumerate(rest[:12])]
    return plan


def twins(L, n) -> dict:
    res = {"twins": 0, "by_route": {}, "refusals_equal": 0, "via_rows": 0, "differences": [], "skipped": 0}
    t0 = datetime.now(UTC).isoformat()
    ps = [t for t in enough(L, n) if billed(L, t)]
    for t in ps:
        t["m"] = {}
        for k in ("w", "a"):
            t[k].update(L.db.bookings.find_one({"id": t[k]["id"]}, {"_id": 0, "block_id": 1, "project_id": 1}))
    blocks = [t["w"]["block_id"] for t in ps]
    done = max(set(blocks), key=blocks.count)
    done_tower(L, done)
    spare = twin_flats(L, n)
    due(L, [t[k]["id"] for t in ps for k in ("w", "a")])
    for i, (kind, refuse, t) in enumerate(plan_of(ps, done)):
        for k in ("w", "a"):  # the pair's flats now (an earlier swap / transfer moved it)
            t["f" + k] = L.db.flats.find_one({"id": L.db.bookings.find_one({"id": t[k]["id"]})["flat_id"]}, {"_id": 0})
            if "other" in t:
                o = t["other"]
                o["f" + k] = L.db.flats.find_one(
                    {"id": L.db.bookings.find_one({"id": o[k]["id"]})["flat_id"]}, {"_id": 0}
                )
        got = prepare(L, kind, refuse, t, spare, i)
        m = t["m"]  # the pair's twin map, kept across its routes (a swap partner's numbers stay mapped)
        if kind == "swap":
            m.update(t["other"]["m"])
        if got and "probe" in got:
            res.setdefault("complete_probe", got["probe"])
        if got is None:
            res["skipped"] += 1
            continue
        settle(L, t["w"]["id"], t["a"]["id"], t0)
        fw0 = [L.db.flats.find_one({"id": w_["id"]}, {"_id": 0}) for _, w_ in got["fl"]]
        fa0 = [L.db.flats.find_one({"id": a_["id"]}, {"_id": 0}) for a_, _ in got["fl"]]
        since = datetime.now(UTC).isoformat()
        sw, w = send(L, "web", kind, *got["w"])
        sa, a = send(L, "app", kind, *got["a"])
        r = res["by_route"].setdefault(kind, {"twins": 0, "ok": 0, "refused": 0})
        r["twins"] += 1
        r["ok" if sw < 400 else "refused"] += 1
        if sw >= 400:
            r.setdefault("samples", {}).setdefault(f"{sw}:{w.get('code')}", str(w.get("detail"))[:120])
            res["refusals_equal"] += sw == sa and w.get("code") == a.get("code") and w.get("detail") == a.get("detail")
        res["twins"] += 1
        settle(L, t["w"]["id"], t["a"]["id"], since)
        ow = [t["other"]["w"]["id"]] if kind == "swap" else []
        oa = [t["other"]["a"]["id"]] if kind == "swap" else []
        rw = snapshot(L, t["w"]["id"], since, ow, [w_ for _, w_ in got["fl"]], fw0)
        ra = snapshot(L, t["a"]["id"], since, oa, [a_ for a_, _ in got["fl"]], fa0)
        res["via_rows"] += strip_via(ra["audit_logs"])
        for fa, fw in got["fl"]:
            m[fa["flat_number"]] = fw["flat_number"]
        for x, y in ((ra["booking"], rw["booking"]), (ra["others"], rw["others"]), (ra["demands"], rw["demands"]),
                     (ra["ledger_entries"], rw["ledger_entries"]), (ra["refunds"], rw["refunds"]), (ra["flats"], rw["flats"]),
                     (ra["generated_documents"], rw["generated_documents"]), (ra.get("payments"), rw.get("payments")), (t["ca"], t["cw"]), (a, w)):  # fmt: skip
            pairs_map(m, x, y)
        if kind == "swap":
            t["other"]["m"].update(m)
        d = diffs(drop(norm({"answer": a, **ra}, m)), drop(norm({"answer": w, **rw}, {})))
        if sw != sa or d:
            res["differences"].append({"i": i, "kind": kind, "refuse": refuse, "status": [sw, sa], "diff": d[:8]})
    res["PASS"] = not res["differences"] and len(res["by_route"]) == 4 and all(
        r["twins"] >= 10 and r["refused"] >= 2 and r["ok"] >= 3 for r in res["by_route"].values())  # fmt: skip
    return res


def races(L, kinds, n=50) -> dict:
    """n phone/phone (two Owner phones) + n phone/website races per route, on one fresh copy per part: transfer + refund
    pay (+ 100 replays of stored refund-pay answers) | complete (on done towers, apart: the copy has too few bookings)."""
    keys, out = phones(L, 2), {}
    ps = [t for t in enough(L, n + 40) if billed(L, t)]
    bids = [t[k]["id"] for t in ps for k in ("w", "a")]
    due(L, bids)
    act = {"company_id": L.home, "status": "Active"}
    per = {}
    for b in L.db.bookings.find(act, {"block_id": 1}):
        per[b["block_id"]] = per.get(b["block_id"], 0) + 1
    comp = []  # the towers made done for complete (the fullest first), apart from transfer / refund pay
    for blk in sorted(per, key=lambda x: -per[x]) if "complete" in kinds else []:
        if sum(per[x] for x in comp) >= 2 * n + 70:  # ~2 in 3 of the copy's own bookings can be paid up
            break
        comp.append(blk)
    free = list(L.db.flats.find({"company_id": L.home, "status": "Available", "block_id": {"$nin": comp}},
                                {"_id": 0, "id": 1}).sort("id", 1))[10:]  # fmt: skip  # 10 stay free (transfer targets)
    for i, f in enumerate(free):  # single bookings on the rest (the pool for transfer / refund pay)
        c = twin_customers(L, 500 + i)[0]
        if "id" in c:
            L.web("/bookings", "owner", {"booking_date": BD, "plan_acceptance_mode": "In person", "price": {"p5": 0},
                                         "flat_id": f["id"], "customer_id": c["id"]})  # fmt: skip
        else:
            time.sleep(61)
    pool = [b["id"] for b in L.db.bookings.find({**act, "block_id": {"$nin": comp}}, {"id": 1}).sort("id", 1)]
    bids = [b for b in bids if b in pool] + [b for b in pool if b not in bids]  # lab twins first, then the copy's own
    out["pools"] = {"pairs": len(ps), "complete_towers": len(comp), "complete_bookings": sum(per[x] for x in comp),
                    "transfer_refund": len(bids)}  # fmt: skip
    targets = {}

    def todo(
        kind,
    ):  # each route's targets, built just before its races (a moved booking is then cancelled for a refund)
        if kind == "transfer":
            return [
                (b, None) for b in (bids * 3)[: 2 * n]
            ]  # a booking may move again  # the flat: one free at race time (a moved booking frees its own)
        if kind == "refund_pay":
            return [(r, pay_body(L)) for r in (refund_of(L, b) for b in bids[: 2 * n + 20]) if r]
        mine = []
        for blk in comp:
            done_tower(L, blk)
            for b in L.db.bookings.find({**act, "block_id": blk}, {"id": 1}):
                left = paid_up(L, b["id"], f"race{len(mine)}")
                bk = L.db.bookings.find_one({"id": b["id"]}, {"construction_percent": 1})
                if (
                    "refused" not in left
                    and (bk.get("construction_percent") or 0) >= 100
                    and left.get("due_paise", 1) == 0
                ):
                    mine.append(b["id"])
        towers = len(comp)
        out["complete_setup"] = {"towers": towers, "completable": len(mine)}
        return [(b, {}) for b in mine]

    for kind in kinds:
        targets[kind] = todo(kind)
        res = out[kind] = {
            "targets": len(targets[kind]),
            "phone_phone": 0,
            "phone_web": 0,
            "two_ok": 0,
            "double": 0,
            "answers": {},
        }
        for j, (tgt, body) in enumerate(targets[kind][: 2 * n]):
            mode, got = ("phone_phone", "phone_web")[j % 2], []
            if body is None:
                f = L.db.flats.find_one({"company_id": L.home, "status": "Available", "block_id": {"$nin": comp}}, {"id": 1},
                                        sort=[("id", 1)])  # fmt: skip
                body = {"new_flat_id": f["id"], "reason": "race"}

            def one(via, key, kind=kind, tgt=tgt, body=body, got=got):
                got.append(send(L, via, kind, tgt, dict(body), key)[0])

            before = marks(L, kind, tgt)
            second = ("app", keys[1]) if mode == "phone_phone" else ("web", None)
            th = [threading.Thread(target=one, args=("app", keys[0])), threading.Thread(target=one, args=second)]
            [x.start() for x in th]
            [x.join() for x in th]
            res[mode] += 1
            res["two_ok"] += sum(s < 300 for s in got) > 1
            res["answers"][str(sorted(got))] = res["answers"].get(str(sorted(got)), 0) + 1
            res["double"] += applied_twice(L, kind, tgt, before, res)
    rp = targets["refund_pay"][2 * n : 2 * n + 10] if "refund_pay" in kinds else []
    rep = out["replays"] = {"replays": 0, "bad": 0}
    for tgt, body in rp:
        k = uuid.uuid4().hex
        L.call("POST", V1 + "/unlock", keys[0], {"pin": PIN})
        first = L.call("POST", f"{S}/refunds/{tgt}/pay", keys[0], body, hdr={"Idempotency-Key": k})[:2]
        for _ in range(10):
            while True:
                st, js, r = L.call("POST", f"{S}/refunds/{tgt}/pay", keys[0], body, hdr={"Idempotency-Key": k})
                if not wait(r):
                    break
            rep["replays"] += 1
            rep["bad"] += (st, js) != first
    out["PASS"] = ((rep["replays"] >= 100 or "refund_pay" not in kinds) and rep["bad"] == 0
                   and all(out[k]["double"] == out[k]["two_ok"] == 0 for k in kinds)
                   and min(min(out[k]["phone_phone"], out[k]["phone_web"]) for k in kinds) >= n)  # fmt: skip
    return out


def marks(L, kind, tgt) -> list:
    """What one application leaves: its audit row (+ for a refund payout its children and contras, reported)."""
    if kind == "refund_pay":
        rf = L.db.refunds.find_one({"id": tgt}, {"booking_id": 1})
        return [L.db.audit_logs.count_documents({"entity_id": tgt, "action": "refund.paid"}),
                L.db.refunds.count_documents({"parent_refund_id": tgt}),
                L.db.ledger_entries.count_documents({"booking_id": rf["booking_id"], "ref_id": tgt})]  # fmt: skip
    action = "booking.transfer" if kind == "transfer" else "booking.complete"
    return [L.db.audit_logs.count_documents({"entity_id": tgt, "action": action})]


def applied_twice(L, kind, tgt, before, res) -> bool:
    now = marks(L, kind, tgt)
    for j, x in enumerate(now[1:], 1):  # children / contras written by the race (one payout: <= 2 each)
        res[f"max_delta_{j}"] = max(res.get(f"max_delta_{j}", 0), x - before[j])
    return now[0] - before[0] > 1 or any(x - y > 2 for x, y in zip(now[1:], before[1:], strict=True))


def p5(L) -> dict:
    """The two refund reads for Owner, Accounts (no P5), Sales and the one-project person: equal, no extra P5 key."""
    res = {"checked": 0, "equal": 0, "extra": [], "unequal": []}
    ps = [t for t in enough(L, 8) if billed(L, t)][:4]
    bids = [t[k]["id"] for t in ps for k in ("w", "a")]
    for b in bids[:4]:
        refund_of(L, b)
    bids += L.db.refunds.distinct("booking_id", {"company_id": L.home})[:8]
    reads = [(f"/bookings/{b}/refunds", {}) for b in bids] + [("/refunds", {}), ("/refunds", {"status": "Due"}),
                                                               ("/refunds", {"page_size": 50})]  # fmt: skip
    for who in ("owner", "accounts", "sales", "partner"):
        for path, q in reads:
            sw, w, _ = L.call("GET", "/api" + path, L.tok[who], params=q)
            sa, a, _ = L.call("GET", S + path, L.key[who], params=q)
            if isinstance(a, dict) and a.get("next_part", 0) is None:  # the app's parts protocol (BKA3a), nothing more
                a.pop("next_part")
            res["checked"] += 1
            same = sa == sw and (sa != 200 or rid(a) == rid(w))
            res["equal"] += same
            extra = p5_keys(a) - p5_keys(w) if sa == 200 else set()
            if extra:
                res["extra"].append([who, path, sorted(extra)[:5]])
            if not same:
                res["unequal"].append([who, path, q, sw, sa, diffs(a, w)[:4] if sa == sw == 200 else None])
    res["PASS"] = not res["extra"] and not res["unequal"]
    return res


def deny(L) -> dict:
    """JRN-1021 on the 4 L3 writes: no stamp / a 130 s one -> 401; Sales without the right -> the website's 403; the
    one-project person on another project -> the website's own refusal; nothing written."""
    L.tick("partner", add=("sales.booking.transfer", "sales.booking.edit", "finance.refund.pay"))
    mine = set(L.user("partner").get("project_scope") or [])
    t = next(x for x in enough(L, 3) if billed(L, x))
    own = t["w"]["id"]
    rf = refund_of(L, t["a"]["id"])
    out_b = L.db.bookings.find_one(
        {"company_id": L.home, "status": "Active", "project_id": {"$nin": list(mine)}}, {"id": 1}
    )["id"]
    out_r = L.db.refunds.find_one({"company_id": L.home, "status": {"$ne": "Paid"}, "project_id": {"$nin": list(mine)},
                                   "parent_refund_id": None}, {"id": 1})  # fmt: skip
    L1.quiet(L, [own, out_b])
    before = {x: L1.state(L, x) for x in (own, out_b)}
    cases = (("transfer", own, {"new_flat_id": t["fw"]["id"], "reason": "deny"}), ("swap", own, {"other_booking_id": out_b, "reason": "deny"}),
             ("complete", own, {}), ("refund_pay", rf, pay_body(L)))  # fmt: skip
    lid, rows_ = L.link_id("owner"), []
    for kind, tgt, body in cases:
        st = []
        for at in (None, datetime.now(UTC) - timedelta(seconds=130)):
            L.db.owner_app_links.update_one(
                {"id": lid}, {"$unset": {"pin_ok_at": ""}} if at is None else {"$set": {"pin_ok_at": at}}
            )
            r = L.call(
                "POST", S + ROUTE[kind].format(b=tgt), L.key["owner"], body, hdr={"Idempotency-Key": uuid.uuid4().hex}
            )
            st.append([r[0], r[1].get("code")])
        path = ROUTE[kind].format(b=tgt)
        sw, w, _ = L.web(path, "sales", body)
        sa, a, _ = L.app(path, "sales", body)
        po = ROUTE[kind].format(b=(out_r or {}).get("id", "x") if kind == "refund_pay" else out_b)
        pw, pjw, _ = L.web(po, "partner", body)
        pa, pja, _ = L.app(po, "partner", body)
        rows_.append({"route": kind, "stamp": st, "sales": [sw, sa, (w.get("code"), w.get("detail")) == (a.get("code"), a.get("detail"))],
                      "other_project": [pw, pa, (pjw.get("code"), pjw.get("detail")) == (pja.get("code"), pja.get("detail"))]})  # fmt: skip
    changed = [x for x, s0 in before.items() if L1.state(L, x) != s0]
    res = {"rows": rows_, "written": len(changed)}
    res["PASS"] = not changed and all(
        r["stamp"] == [[401, "PIN_REQUIRED"]] * 2 and r["sales"][0] == r["sales"][1] and r["sales"][2]
        and r["other_project"][0] == r["other_project"][1] and r["other_project"][2] for r in rows_)  # fmt: skip
    return res


def lock(L) -> dict:
    """JRN-1028: 10 transfers in flight (3 Owner phones + 7 website) while the company locks -> each whole or none; then
    transfer, swap, complete and refund pay on the app answer 409 and write nothing."""
    tok = L.call("POST", "/api/auth/staff/login", body={"code": L.code, "phone": L.phone["owner"], "pin": PIN})[1][
        "access_token"
    ]
    if not L.call("GET", "/api/emergency-lock", tok)[1].get("set"):
        L.call("PUT", "/api/emergency-lock", tok,
               {"password": os.environ["OWNER_BOOTSTRAP_PASSWORD"], "lock_code": LK, "unlock_code": UL})  # fmt: skip
    ps = [t for t in enough(L, 8) if billed(L, t)]
    bids = [t[k]["id"] for t in ps for k in ("w", "a")][:12]
    spare = [f for p in twin_flats(L, 6) for f in p]
    keys, got = phones(L, 3), []
    nk = min(10, len(bids) - 2, len(spare) - 1)  # R12b-K lab copy: as many in flight as today's preview copy allows
    moves = [(b, spare.pop()["id"]) for b in bids[:nk]]
    old = {b: L.db.bookings.find_one({"id": b})["flat_id"] for b, _ in moves}
    for k in keys:
        L.call("POST", V1 + "/unlock", k, {"pin": PIN})

    def one(b, f, i):
        body = {"new_flat_id": f, "reason": "locked race"}
        if i < 3:
            r = L.call("POST", f"{S}/bookings/{b}/transfer", keys[i], body, hdr={"Idempotency-Key": uuid.uuid4().hex})
        else:
            r = L.web(f"/bookings/{b}/transfer", "owner", body)
        got.append(["app" if i < 3 else "web", r[0], r[1].get("code") if isinstance(r[1], dict) else None])

    th = [threading.Thread(target=one, args=(b, f, i)) for i, (b, f) in enumerate(moves)]
    [t.start() for t in th]
    time.sleep(0.15)
    L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": LK})
    [t.join() for t in th]
    time.sleep(2)
    pb, ob = bids[nk], bids[nk + 1]
    rf = L.db.refunds.find_one({"status": "Pending", "company_id": L.home}, {"id": 1}) or {"id": "none"}
    before, locked = [state(L, pb), state(L, ob)], []
    for route, body, tgt in (("transfer", {"new_flat_id": spare.pop()["id"], "reason": "locked"}, pb),
                             ("swap", {"other_booking_id": ob, "reason": "locked"}, pb), ("complete", {}, pb),
                             ("refund_pay", pay_body(L), rf["id"])):  # fmt: skip
        L.call("POST", V1 + "/unlock", keys[0], {"pin": PIN})
        st, js, _ = L.call(
            "POST", S + ROUTE[route].format(b=tgt), keys[0], body, hdr={"Idempotency-Key": uuid.uuid4().hex}
        )
        locked.append([route, st, js.get("code") if isinstance(js, dict) else None])
    locked_written = int([state(L, pb), state(L, ob)] != before)
    L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": UL})
    time.sleep(3)
    whole = none = partial = 0
    for b, f in moves:
        bk = L.db.bookings.find_one({"id": b}, {"_id": 0, "flat_id": 1})
        parts = [bk["flat_id"] == f, L.db.flats.find_one({"id": f})["status"] != "Available",
                 L.db.flats.find_one({"id": old[b]})["status"] == "Available",
                 L.db.audit_logs.count_documents({"entity_id": b, "action": "booking.transfer"}) == 1]  # fmt: skip
        whole += all(parts)
        none += not any(parts)
        partial += any(parts) and not all(parts)
    res = {"in_flight": {"sent": len(got), "whole": whole, "none": none, "partial": partial},
           "statuses": sorted(str(x) for x in got), "locked": locked, "locked_written": locked_written}  # fmt: skip
    res["PASS"] = partial == 0 and whole + none == len(moves) and len(moves) >= 4 and locked_written == 0 and all(x[1] == 409 for x in locked)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=60)
    ap.add_argument("--part", choices=("twins", "races", "races_complete", "p5", "lock"), default="twins")
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)
    L = setup(a)
    L1.rule(L, "proportional")
    since = datetime.now(UTC).isoformat()
    parts = {"twins": lambda: twins(L, a.n), "races": lambda: races(L, ("transfer", "refund_pay")),
             "races_complete": lambda: races(L, ("complete",)), "p5": lambda: {"p5": p5(L), "deny": deny(L)},
             "lock": lambda: lock(L)}  # fmt: skip
    out = parts[a.part]()
    if a.part == "p5":
        out["PASS"] = out["p5"]["PASS"] and out["deny"]["PASS"]
    out = {a.part: out, "gaps": gaps(L, since), "receipts": gap_check(L, since)}
    out["PASS"] = out[a.part]["PASS"] and out["gaps"]["PASS"]
    Path(a.out).write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({k: (v.get("PASS") if isinstance(v, dict) else v) for k, v in out.items()}))
    sys.exit(0 if out["PASS"] else 1)


if __name__ == "__main__":
    main()
