"""phase-bkal1 (BKA-LIFE L1) lab on one fresh BKA3a copy: lifecycle twins, cancel races + replays, the gap check and the
P5 scan on the new reads. Website twin (Owner on /api/bookings/...) vs app twin (the same person on the owner-app
wrapper), on twin bookings made alike on the website. Reuses the BKA5a lab helpers.
python tools/lab/bkal1_lab.py --base URL --db DB --out OUT [--n 48]"""

import argparse
import json
import threading
import uuid
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

from bka5a_lab import (
    book_pairs,
    diffs,
    drop,
    gap_check,
    joined,
    norm,
    p5_keys,
    pairs_map,
    rows,
    settle,
    setup,
    strip_via,
)
from oa2_common import wait

SIGNED = (date.today() - timedelta(days=5)).isoformat()
KINDS = ("signed", "correct", "demand", "cancel")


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


def pairs(L, n) -> list:
    """Half the twins proportional (the old agreement-signed action can mark them), half p5_first (it refuses: REQ-535)."""
    # other-charges demand: a v2 booking's only line (GST) is raised at booking / by stage, so on the website (and here)
    # the demand is refused ALREADY_DEMANDED on every booking — 0 undemanded lines on preview; ok = 0 is expected
    rule(L, "proportional")
    out = book_pairs(L, n // 2)
    rule(L, "p5_first")
    return out + book_pairs(L, n - n // 2)


def twins(L, n) -> dict:
    res = {"twins": 0, "by_route": {}, "refusals_equal": 0, "via_rows": 0, "differences": []}
    t0 = datetime.now(UTC).isoformat()
    for i, t in enumerate(pairs(L, n)):
        bw, ba = t["w"], t["a"]
        settle(L, bw["id"], ba["id"], t0)
        since = datetime.now(UTC).isoformat()
        kind, refuse = KINDS[i % 4], i % 12 >= 8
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
        for x, y in ((ra["booking"], rw["booking"]), (ra["demands"], rw["demands"]), (ra["ledger_entries"], rw["ledger_entries"]),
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
        and all(r["ok"] >= 3 for k, r in res["by_route"].items() if k != "other-charges/demand")
    )
    return res


def races(L, n=50) -> dict:
    """Cancel: n phone/phone and n phone/website races on fresh bookings + 100 replays of stored answers."""
    res = {"phone_phone": 0, "phone_web": 0, "double": 0, "replays": 0, "replay_bad": 0}
    pairs = book_pairs(L, n)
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
    for t in book_pairs(L, 10):
        bid, k = t["a"]["id"], uuid.uuid4().hex
        first = L.app(f"/bookings/{bid}/cancel", "owner", dict(body), k)[:2]
        for _ in range(10):
            again = L.app(f"/bookings/{bid}/cancel", "owner", dict(body), k, pin=False)[:2]
            res["replays"] += 1
            res["replay_bad"] += again != first
    res["PASS"] = res["double"] == 0 and res["replay_bad"] == 0
    return res


def p5(L) -> dict:
    """The P5 scan on the two new reads: the app shows a person no P5 key the website doesn't show them."""
    res = {"checked": 0, "extra": []}
    bids = [b["id"] for b in L.db.bookings.find({"company_id": L.home, "status": "Active"}, {"id": 1}).limit(15)]
    for who in ("owner", "accounts", "sales", "partner"):
        for bid in bids:
            for path in (f"/bookings/{bid}/cancellation-preview", f"/bookings/{bid}/agreement"):
                sw, w = L.call("GET", "/api" + path, L.tok[who])[:2]
                sa, a = joined(L, who, path, {})
                res["checked"] += 1
                extra = p5_keys(a) - p5_keys(w) if sa == 200 else set()
                if sa != sw or extra:
                    res["extra"].append([who, path, sw, sa, sorted(extra)[:5]])
    res["PASS"] = not res["extra"]
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=60)
    ap.add_argument("--part", choices=("twins", "races", "p5"), default="twins")
    a = ap.parse_args()
    L = setup(a)
    since = datetime.now(UTC).isoformat()
    out = {"twins": lambda: twins(L, a.n), "races": lambda: races(L), "p5": lambda: p5(L)}[a.part]()
    out = {a.part: out, "gaps": gap_check(L, since)}
    out["PASS"] = out[a.part]["PASS"] and out["gaps"].get("PASS", True)
    Path(a.out).write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({k: (v.get("PASS") if isinstance(v, dict) else v) for k, v in out.items()}))


if __name__ == "__main__":
    main()
