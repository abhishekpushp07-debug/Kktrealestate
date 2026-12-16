"""phase-bkal2 (BKA-LIFE L2) lab: waivers, each part on one fresh BKA3a copy — twins (request incl. the Owner's
self-approved one, approve + PIN, reject, cancel; refusals included), approve races + replays, the P5 scan on the
waiver reads + the refusals (JRN-1021), the lock mid-approve (JRN-1028) and the gap check (waiver + credit-note numbers
too) after every part. Website twin vs app twin on twin bookings made alike on the website. Reuses the L1/BKA5a helpers.
python tools/lab/bkal2_lab.py --base URL --db DB --out OUT --part twins|races|p5|lock [--n 60]"""

import argparse
import hashlib
import json
import os
import re
import sys
import threading
import time
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

import bkal1_lab as L1
from bka3c_lab import PIN
from bka5a_lab import (
    LK,
    MAPK,
    UL,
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
)
from bkal1_lab import enough, gaps, quiet
from oa2_common import V1, wait

MAPK |= {"waiver_number", "cn_number", "waiver_id"}
L1.SERIES = L1.SERIES + (("waivers", "waiver_number"), ("waivers", "cn_number"))
KINDS = ("request", "self", "approve", "reject", "cancel")
ACC = {"kind": "share", "share": "Account"}


def share_of(L, bid, rupees) -> dict:
    """The share with that much open (the website's own summary): Account first, else Cash (a P5 booking may bill the
    booking stage on Cash only)."""
    sm = (L.db.bookings.find_one({"id": bid}, {"summary": 1}) or {}).get("summary") or {}
    cash = sm.get("account_due_paise", 0) < rupees * 100 <= sm.get("cash_due_paise", 0)
    return {"kind": "share", "share": "Cash" if cash else "Account"}


def req(L, via, who, bid, rupees, target=None, reason="lab waiver") -> tuple[int, dict]:
    body = {"booking_id": bid, "target": target or share_of(L, bid, rupees), "amount": rupees, "reason": reason}
    return (L.web("/waivers", who, body) if via == "web" else L.app("/waivers", who, body, pin=who == "owner"))[:2]


def do(L, via, who, wid, verb, reason="lab decision") -> tuple[int, dict]:
    path, body = f"/waivers/{wid}/{verb}", ({} if verb == "approve" else {"reason": reason})
    return (L.web(path, who, body) if via == "web" else L.app(path, who, body, pin=verb in ("approve", "cancel")))[:2]


def billed(L, t) -> bool:
    """Both twins on a tower with a payment plan (a tower without one bills nothing: nothing to waive)."""
    return all((L.db.bookings.find_one({"id": t[k]["id"]}, {"payment_plan_id": 1}) or {}).get("payment_plan_id")
               for k in ("w", "a"))  # fmt: skip


def due(L, bids, cap=20) -> None:
    """Until the new bookings' booking-stage bill has landed (the website raises it just after the booking)."""
    t = time.time()
    while time.time() - t < cap:
        q = {
            "id": {"$in": list(bids)},
            "$or": [{"summary.account_due_paise": {"$gt": 0}}, {"summary.cash_due_paise": {"$gt": 0}}],
        }
        if L.db.bookings.count_documents(q) == len(set(bids)):
            return
        time.sleep(1)


def waivers_of(L, bid) -> list:
    return list(L.db.waivers.find({"booking_id": bid}, {"_id": 0}).sort([("requested_at", 1), ("waiver_number", 1)]))


def prepare(L, kind, refuse, bid) -> str | None:
    """The website's own steps before the action under test (the same on both twins); the waiver to act on."""
    if kind in ("request", "self"):
        return None
    st, js = req(L, "web", "accounts", bid, 500)
    if st != 201:
        print("setup request refused", kind, st, str(js)[:200], file=sys.stderr)
        return "-"
    wid = js["id"]
    if (kind == "approve" and refuse) or kind == "cancel" and not refuse:
        assert do(L, "web", "owner", wid, "approve")[0] == 200
    if kind == "reject" and refuse:
        assert do(L, "web", "owner", wid, "reject")[0] == 200
    return wid


def act(L, via, kind, refuse, bid, wid) -> tuple[str, tuple[int, dict]]:
    """The action under test. Refused: an amount over the open dues (422), decided already (409 WAIVER_STATE), or
    cancelling a pending one (409)."""
    if kind == "request":
        return "request", req(L, via, "accounts", bid, 10**9 if refuse else 500)
    if kind == "self":  # the Owner's own request is approved at once (REQ-251)
        return "request", req(L, via, "owner", bid, 10**9 if refuse else 400)
    return kind, do(L, via, "owner", wid, kind)


def twins(L, n) -> dict:
    res = {"twins": 0, "by_route": {}, "refusals_equal": 0, "via_rows": 0, "differences": []}
    t0 = datetime.now(UTC).isoformat()
    acts = [(t, j) for i, t in enumerate(x for x in enough(L, n) if billed(L, x)) for j in (2 * i, 2 * i + 1)]
    for i, (t, j) in enumerate(acts):  # two waiver twins on each billed pair (the copy's twin flats run out)
        kind, refuse = KINDS[j % 5], j % 15 >= 10
        bw, ba = t["w"]["id"], t["a"]["id"]
        due(L, [bw, ba])
        wids = {x: prepare(L, kind, refuse, x) for x in (bw, ba)}
        if "-" in wids.values():  # the setup itself was refused on a twin: not a twin of the route under test
            res["skipped"] = res.get("skipped", 0) + 1
            continue
        settle(L, bw, ba, t0)
        since = datetime.now(UTC).isoformat()
        route, (sw, w) = act(L, "web", kind, refuse, bw, wids[bw])
        _, (sa, a) = act(L, "app", kind, refuse, ba, wids[ba])
        r = res["by_route"].setdefault(route, {"twins": 0, "ok": 0, "refused": 0})
        r["twins"] += 1
        r["ok" if sw < 400 else "refused"] += 1
        if sw >= 400:
            r.setdefault("samples", {}).setdefault(f"{kind}:{sw}:{w.get('code')}", str(w.get("detail"))[:120])
            res["refusals_equal"] += sw == sa and w.get("code") == a.get("code") and w.get("detail") == a.get("detail")
        res["twins"] += 1
        settle(L, bw, ba, since)
        rw, ra = rows(L, bw, [bw], since), rows(L, ba, [ba], since)
        rw["waivers"], ra["waivers"] = waivers_of(L, bw), waivers_of(L, ba)
        res["via_rows"] += strip_via(ra["audit_logs"])
        m = {}
        for x, y in ((ra["booking"], rw["booking"]), (ra["demands"], rw["demands"]), (ra["ledger_entries"], rw["ledger_entries"]),
                     (ra["waivers"], rw["waivers"]), (ra["generated_documents"], rw["generated_documents"]),
                     (t["fa"], t["fw"]), (t["ca"], t["cw"]), (a, w)):  # fmt: skip
            pairs_map(m, x, y)
        d = diffs(drop(norm({"answer": a, **ra}, m)), drop(norm({"answer": w, **rw}, {})))
        if sw != sa or d:
            res["differences"].append({"i": i, "kind": kind, "refuse": refuse, "status": [sw, sa], "diff": d[:8]})
    res["PASS"] = (
        not res["differences"]
        and len(res["by_route"]) == 4
        and all(r["twins"] >= 10 and r["refused"] >= 2 and r["ok"] >= 3 for r in res["by_route"].values())
    )
    return res


def pending(L, n, per=3) -> list[str]:
    """n pending Account-share waivers asked by Accounts on the website, `per` on each billed booking (the twin flats
    of one copy run out before 2 x 55 bookings)."""
    out = []
    for _ in range(4):
        if len(out) >= n:
            break
        ids = [t[k]["id"] for t in enough(L, -(-(n - len(out)) // (2 * per)) + 2) if billed(L, t) for k in ("w", "a")]
        due(L, ids)
        for x in ids:
            for _ in range(per):
                st, js = req(L, "web", "accounts", x, 300)
                if st == 201:
                    out.append(js["id"])
                else:
                    print("request refused", st, str(js)[:160], file=sys.stderr)
    return out[:n]


def phones(L, k) -> list[str]:
    """The Owner's own link + k - 1 more (3 is the most a person may link)."""
    me, mine = L.user("owner")["id"], L.link_id("owner")
    L.db.owner_app_links.update_many({"user_id": me, "id": {"$ne": mine}, "status": {"$in": ["approved", "linked"]}},
                                     {"$set": {"status": "unlinked"}})  # fmt: skip
    return [L.key["owner"]] + [L.link("owner", f"bkal2-{j}-{uuid.uuid4().hex[:4]}") for j in range(k - 1)]


def app_approve(L, key, wid, idem=None, verb="approve") -> tuple[int, dict]:
    """A fresh stamp, then the approve; a 429 SLOW_DOWN (30 writes a minute per phone) waits its Retry-After, as the app."""
    hdr = {"Idempotency-Key": idem or uuid.uuid4().hex}
    while True:
        L.call("POST", V1 + "/unlock", key, {"pin": PIN})
        body = {} if verb == "approve" else {"reason": "race cancel"}
        st, js, r = L.call("POST", f"{S}/waivers/{wid}/{verb}", key, body, hdr=hdr)
        if not wait(r):
            return st, js


def approved_twice(L, wid) -> bool:
    w = L.db.waivers.find_one({"id": wid}, {"_id": 0})
    audits = L.db.audit_logs.count_documents({"entity_id": w["booking_id"], "action": {"$regex": "^waiver.(self_)?approve$"},
                                              "after.waiver_number": w["waiver_number"]})  # fmt: skip
    credits = L.db.ledger_entries.count_documents({"booking_id": w["booking_id"], "ref": w.get("cn_number") or "-"})
    return audits > 1 or credits > len(w.get("entries") or [])


def twice(L, wid, verb) -> bool:
    w = L.db.waivers.find_one({"id": wid}, {"_id": 0})
    if verb == "approve":
        return approved_twice(L, wid)
    q = {"entity_id": w["booking_id"], "action": "waiver.cancel", "after.waiver_number": w["waiver_number"]}
    return L.db.audit_logs.count_documents(q) > 1


def races(L, n=50, verb="approve") -> dict:
    """Approve (or cancel, L2-r1): n phone/phone (two Owner phones) and n phone/website races + 100 replays."""
    res = {"verb": verb, "phone_phone": 0, "phone_web": 0, "double": 0, "two_200": 0, "no_200": 0, "replays": 0,
           "replay_bad": 0, "answers": {}}  # fmt: skip
    keys, wids = phones(L, 2), pending(L, 2 * n + 10)
    if verb == "cancel":  # approved first, on the website
        wids = [w for w in wids if do(L, "web", "owner", w, "approve")[0] == 200]
    for j, wid in enumerate(wids[: 2 * n]):
        mode, out = ("phone_phone", "phone_web")[j % 2], []
        calls = [lambda wid=wid, out=out: out.append(app_approve(L, keys[0], wid, verb=verb)[0])]
        calls.append((lambda wid=wid, out=out: out.append(app_approve(L, keys[1], wid, verb=verb)[0])) if mode == "phone_phone"
                     else (lambda wid=wid, out=out: out.append(do(L, "web", "owner", wid, verb)[0])))  # fmt: skip
        th = [threading.Thread(target=c) for c in calls]
        [x.start() for x in th]
        [x.join() for x in th]
        res[mode] += 1
        res["two_200"] += out.count(200) > 1
        res["no_200"] += 200 not in out
        res["answers"][str(sorted(out))] = res["answers"].get(str(sorted(out)), 0) + 1
        res["double"] += twice(L, wid, verb)
    for wid in wids[2 * n :]:
        k = uuid.uuid4().hex
        first = app_approve(L, keys[0], wid, k, verb)
        body = {} if verb == "approve" else {"reason": "race cancel"}
        for _ in range(10):
            while True:
                st, js, r = L.call("POST", f"{S}/waivers/{wid}/{verb}", keys[0], body, hdr={"Idempotency-Key": k})
                if not wait(r):
                    break
            res["replays"] += 1
            res["replay_bad"] += (st, js) != first
    res["PASS"] = (res["double"] == res["two_200"] == res["replay_bad"] == res["no_200"] == 0 and res["replays"] >= 100
                   and min(res["phone_phone"], res["phone_web"]) >= n)  # fmt: skip
    return res


def state(L, bid) -> str:
    """Everything an L2 write touches for one booking (a change = a write)."""
    b = L.db.bookings.find_one({"id": bid}, {"_id": 0})
    n = {c: L.db[c].count_documents({"booking_id": bid}) for c in ("demands", "ledger_entries", "notifications")}
    n["audit"] = sorted(r.get("action", "") for r in L.db.audit_logs.find({"entity_id": bid}, {"action": 1}))
    return json.dumps([b, waivers_of(L, bid), n], default=str, sort_keys=True)


def deny(L) -> dict:
    """JRN-1021 for L2: approve without a stamp / with a 130 s one -> 401; Sales (no waiver right) -> the website's
    403 on every write; a one-project person with the rights on another project's booking / waiver -> the website's own
    refusal (404; cancel: its Owner-only 403 first); nothing written by any of them."""
    L.tick("partner", add=("finance.waiver.request", "finance.waiver.approve", "finance.waiver.view"))
    mine = set(L.user("partner").get("project_scope") or [])
    t = next(x for x in enough(L, 3) if billed(L, x))
    own, twin = t["w"]["id"], t["a"]["id"]
    due(L, [own, twin])
    outside = L.db.bookings.find_one({"company_id": L.home, "status": "Active", "project_id": {"$nin": list(mine)},
                                      "summary.account_due_paise": {"$gt": 100000}}, {"_id": 0, "id": 1})["id"]  # fmt: skip
    w_own, w_out = req(L, "web", "accounts", own, 300)[1]["id"], req(L, "web", "accounts", outside, 300)[1]["id"]
    w_ok = req(L, "web", "accounts", own, 200)[1]["id"]
    assert do(L, "web", "owner", w_ok, "approve")[0] == 200  # an approved one for cancel
    w_cn = req(L, "web", "accounts", outside, 150)[1]["id"]
    assert do(L, "web", "owner", w_cn, "approve")[0] == 200  # another project's credit note (WB-L2a)
    quiet(L, [own, outside])
    before = {x: state(L, x) for x in (own, outside)}
    lid, rows_, stamp = L.link_id("owner"), [], {}
    stamped = (("approve", f"/waivers/{w_own}/approve", {}), ("cancel", f"/waivers/{w_ok}/cancel", {"reason": "deny"}),
               ("own_request", "/waivers", {"booking_id": own, "target": ACC, "amount": 100, "reason": "deny"}))  # fmt: skip
    for route, path, body in stamped:  # L2-r1: approve, cancel and the Owner's own request take a stamp
        got = []
        for at in (None, datetime.now(UTC) - timedelta(seconds=130)):
            op = {"$unset": {"pin_ok_at": ""}} if at is None else {"$set": {"pin_ok_at": at}}
            L.db.owner_app_links.update_one({"id": lid}, op)
            r = L.call("POST", S + path, L.key["owner"], body, hdr={"Idempotency-Key": uuid.uuid4().hex})
            got.append([r[0], r[1].get("code")])
        stamp[route] = {"no_pin": got[0], "old_pin": got[1]}
    acc = L.call("POST", S + "/waivers", L.key["accounts"], {"booking_id": twin, "target": ACC, "amount": 100,
                                                              "reason": "deny"}, hdr={"Idempotency-Key": uuid.uuid4().hex})  # fmt: skip
    stamp["accounts_request_no_pin"] = acc[0]  # on the twin booking (not compared): the website's 201
    cases = (("request", "/waivers", {"booking_id": own, "target": ACC, "amount": 100, "reason": "deny"},
              {"booking_id": outside, "target": ACC, "amount": 100, "reason": "deny"}),
             ("approve", f"/waivers/{w_own}/approve", {}, None), ("reject", f"/waivers/{w_own}/reject", {"reason": "deny"}, None),
             ("cancel", f"/waivers/{w_ok}/cancel", {"reason": "deny"}, None))  # fmt: skip
    for route, path, body, body_out in cases:
        sw, w, _ = L.web(path, "sales", body)
        sa, a, _ = L.app(path, "sales", body, pin=route in ("approve", "cancel"))
        po = path.replace(w_own, w_out).replace(w_ok, w_out) if body_out is None else path
        pw, pjw, _ = L.web(po, "partner", body_out or body)
        pa, pja, _ = L.app(po, "partner", body_out or body, pin=route in ("approve", "cancel"))
        rows_.append({"route": route, "sales": [sw, sa, (w.get("code"), w.get("detail")) == (a.get("code"), a.get("detail"))],
                      "other_project": [pw, pa, (pjw.get("code"), pjw.get("detail")) == (pja.get("code"), pja.get("detail"))]})  # fmt: skip
    cw = L.call("GET", f"/api/waivers/{w_cn}/credit-note.pdf", L.tok["partner"])[0]
    ca = L.call("POST", f"{S}/documents/request", L.key["partner"], {"kind": "credit_note", "waiver_id": w_cn},
                hdr={"Idempotency-Key": uuid.uuid4().hex})  # fmt: skip
    changed = [x for x, s0 in before.items() if state(L, x) != s0]
    res = {
        "stamp": stamp,
        "rows": rows_,
        "written": len(changed),
        "wb_l2a": {"website": cw, "app": [ca[0], ca[1].get("code")]},
    }
    want = {"no_pin": [401, "PIN_REQUIRED"], "old_pin": [401, "PIN_REQUIRED"]}
    res["PASS"] = (not changed and all(stamp[k] == want for k in ("approve", "cancel", "own_request"))
                   and stamp["accounts_request_no_pin"] == 201 and res["wb_l2a"]["app"] == [404, "NOT_FOUND"]
                   and all(r["sales"][:2] == [403, 403] and r["sales"][2] and r["other_project"][0] == r["other_project"][1]
                           and r["other_project"][2] for r in rows_)
                   and [r["other_project"][0] for r in rows_] == [404, 404, 404, 403])  # fmt: skip
    return res


def pdf_sha(b: bytes) -> str:
    """The PDF without its creation stamps (a PDF made a second later is the same document)."""
    return hashlib.sha256(re.sub(rb"/(CreationDate|ModDate|ID) *(\([^)]*\)|\[[^\]]*\])", b"", b)).hexdigest()


def p5(L) -> dict:
    """The waiver reads for Owner, Accounts (no P5), Sales and the one-project person: list (all, per booking, per
    status), the waiver register (JSON) and the credit-note PDF — equal to the website, no P5 key the website lacks."""
    res = {"checked": 0, "equal": 0, "extra": [], "unequal": [], "pdfs": 0}
    ts = [t for t in enough(L, 8) if billed(L, t)][:4]
    due(L, [t[k]["id"] for t in ts for k in ("w", "a")])
    for i, t in enumerate(ts):
        for x in (t["w"]["id"], t["a"]["id"]):
            st, js = req(L, "web", "accounts", x, 250)
            if st != 201:
                continue
            wid = js["id"]
            if i % 4 != 3:
                do(L, "web", "owner", wid, "reject" if i % 4 == 2 else "approve")
            if i % 4 == 1:
                do(L, "web", "owner", wid, "cancel")
    bids = L.db.waivers.distinct("booking_id", {"company_id": L.home})[:10]
    reads = [("/waivers", {})] + [("/waivers", {"status": s}) for s in ("Pending", "Approved", "Rejected", "Cancelled")]
    reads += [("/waivers", {"booking_id": b}) for b in bids]
    reads += [("/waiver-register", {}), ("/waiver-register", {"status": "Approved"})]
    cns = [w["id"] for w in L.db.waivers.find({"company_id": L.home, "cn_number": {"$ne": None}}, {"id": 1}).limit(6)]
    for who in ("owner", "accounts", "sales", "partner"):
        for path, q in reads:
            sw, w, _ = L.call("GET", ("/api/reports" if "register" in path else "/api") + path, L.tok[who], params=q)
            sa, a, _ = L.call("GET", S + path, L.key[who], params=q)
            res["checked"] += 1
            same = sa == sw and (sa != 200 or rid(a) == rid(w))
            res["equal"] += same
            extra = p5_keys(a) - p5_keys(w) if sa == 200 else set()
            if extra:
                res["extra"].append([who, path, q, sorted(extra)[:5]])
            if not same:
                res["unequal"].append([who, path, q, sw, sa, diffs(a, w)[:4] if sa == sw == 200 else None])
        for wid in cns:
            sw, _, rw = L.call("GET", f"/api/waivers/{wid}/credit-note.pdf", L.tok[who])
            sa, ja, _ = L.call("POST", f"{S}/documents/request", L.key[who], {"kind": "credit_note", "waiver_id": wid},
                               hdr={"Idempotency-Key": uuid.uuid4().hex})  # fmt: skip
            fa = L.call("GET", ja["file"], L.key[who])[2] if sa == 200 else None
            res["checked"] += 1
            res["pdfs"] += 1
            same = sw == sa and (sw != 200 or pdf_sha(rw.content) == pdf_sha(fa.content))
            res["equal"] += same
            if not same:
                res["unequal"].append([who, "credit_note", wid, sw, sa])
    res["PASS"] = not res["extra"] and not res["unequal"] and res["pdfs"] >= 12
    return res


def lock(L) -> dict:
    """JRN-1028: 10 approves in flight (3 Owner phones + 7 website) while the company locks -> each whole or none; then
    every L2 write on the app answers 409 and writes nothing."""
    tok = L.call("POST", "/api/auth/staff/login", body={"code": L.code, "phone": L.phone["owner"], "pin": PIN})[1][
        "access_token"
    ]
    if not L.call("GET", "/api/emergency-lock", tok)[1].get("set"):
        L.call("PUT", "/api/emergency-lock", tok,
               {"password": os.environ["OWNER_BOOTSTRAP_PASSWORD"], "lock_code": LK, "unlock_code": UL})  # fmt: skip
    wids, keys, got = pending(L, 12), phones(L, 3), []
    probe_w, probe_ok = wids[10], wids[11]
    assert do(L, "web", "owner", probe_ok, "approve")[0] == 200
    for k in keys:
        L.call("POST", V1 + "/unlock", k, {"pin": PIN})

    def one(wid, i):
        if i < 3:
            r = L.call("POST", f"{S}/waivers/{wid}/approve", keys[i], {}, hdr={"Idempotency-Key": uuid.uuid4().hex})
        else:
            r = L.web(f"/waivers/{wid}/approve", "owner", {})
        got.append(["app" if i < 3 else "web", r[0], r[1].get("code") if isinstance(r[1], dict) else None])

    th = [threading.Thread(target=one, args=(wid, i)) for i, wid in enumerate(wids[:10])]
    [t.start() for t in th]
    time.sleep(0.15)
    L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": LK})
    [t.join() for t in th]
    time.sleep(2)
    pb = L.db.waivers.find_one({"id": probe_w})["booking_id"]
    before, locked = state(L, pb), []
    for route, path, body in (("request", "/waivers", {"booking_id": pb, "target": ACC, "amount": 50, "reason": "locked"}),
                              ("approve", f"/waivers/{probe_w}/approve", {}), ("reject", f"/waivers/{probe_w}/reject", {"reason": "locked"}),
                              ("cancel", f"/waivers/{probe_ok}/cancel", {"reason": "locked"})):  # fmt: skip
        L.call("POST", V1 + "/unlock", keys[0], {"pin": PIN})
        st, js, _ = L.call("POST", S + path, keys[0], body, hdr={"Idempotency-Key": uuid.uuid4().hex})
        locked.append([route, st, js.get("code") if isinstance(js, dict) else None])
    locked_written = int(state(L, pb) != before)
    L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": UL})
    time.sleep(3)
    whole = none = partial = 0
    for wid in wids[:10]:
        w = L.db.waivers.find_one({"id": wid}, {"_id": 0})
        parts = [w["status"] == "Approved", bool(w.get("cn_number")),
                 L.db.ledger_entries.count_documents({"booking_id": w["booking_id"], "ref": w.get("cn_number") or "-"}) > 0,
                 L.db.audit_logs.count_documents({"entity_id": w["booking_id"], "action": "waiver.approve",
                                                  "after.waiver_number": w["waiver_number"]}) == 1]  # fmt: skip
        whole += all(parts)
        none += not any(parts)
        partial += any(parts) and not all(parts)
    res = {"in_flight": {"sent": len(got), "whole": whole, "none": none, "partial": partial},
           "statuses": sorted(str(x) for x in got), "locked": locked, "locked_written": locked_written}  # fmt: skip
    res["PASS"] = partial == 0 and whole + none == 10 and locked_written == 0 and all(x[1] == 409 for x in locked)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=95)
    ap.add_argument("--part", choices=("twins", "races", "races_cancel", "p5", "lock"), default="twins")
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)
    L = setup(a)
    L1.rule(L, "proportional")  # new bookings bill the booking stage on the Account share: open dues to waive
    since = datetime.now(UTC).isoformat()
    parts = {"twins": lambda: twins(L, a.n), "races": lambda: races(L),
             "races_cancel": lambda: races(L, verb="cancel"), "p5": lambda: {"p5": p5(L), "deny": deny(L)},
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
