"""TRF1 (12.1.2) on one fresh BKA3a copy, the WEBSITE only (owner token): 12 transfers + 12 swaps (6 pairs × 2 directions
are not used: each swap is a new pair), each read back. Deterministic order (ids sorted), so two copies on two trees
(12.1.1 vs fix1212) can be compared by `cmp`: only flat_snapshot's display fields may differ.
python tools/lab/trf1_lab.py run|lock|cmp --base URL --db DB --out F.json   (cmp: --base BEFORE.json --db AFTER.json)"""

import argparse
import json
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bka3c_lab import PIN, diffs
from bka5a_lab import setup
from bkal2_lab import LK, UL

DROP = {
    "_id",
    "created_at",
    "updated_at",
    "request_id",
    "at",
    "ts",
    "status_changed_at",
    "transferred_at",
    "swapped_at",
}
SHOW = ("flat_number", "flat_type_code", "flat_type_id", "saleable_sqft", "super_builtup_sqft", "floor")


def clean(x):
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items() if k not in DROP and not k.endswith("_at")}  # times: lab noise
    if isinstance(x, list):
        return [clean(v) for v in x]
    return x


def booking(L, bid):
    b = L.db.bookings.find_one({"id": bid}, {"_id": 0})
    f = L.db.flats.find_one({"id": b["flat_id"]}, {"_id": 0, "flat_number": 1})
    return {"doc": clean(b), "shown": (b.get("flat_snapshot") or {}).get("flat_number"), "flat": f.get("flat_number")}


def pool(L):
    q = {"company_id": L.home, "status": "Active"}
    every = sorted(L.db.bookings.find(q, {"_id": 0, "id": 1, "project_id": 1, "block_id": 1}), key=lambda b: b["id"])
    return [b for b in every if not L.db.payments.count_documents({"booking_id": b["id"], "status": "Pending"})]


def run(L) -> dict:
    calls, used, bks = [], set(), pool(L)
    for b in bks:  # transfers (12 that move): the tower's first Available flat
        if sum(c["route"] == "transfer" and c["status"] < 300 for c in calls) >= 12:
            break
        f = L.db.flats.find_one({"block_id": b["block_id"], "status": "Available"}, {"id": 1}, sort=[("id", 1)])
        if not f:
            continue
        used.add(b["id"])
        st, js = L.web(f"/bookings/{b['id']}/transfer", "owner", {"new_flat_id": f["id"], "reason": "trf1 move",
                                                                  "price_handling": "keep_agreement"})[:2]  # fmt: skip
        calls.append(
            {"route": "transfer", "id": b["id"], "status": st, "body": clean(js), "after": [booking(L, b["id"])]}
        )
    rest = [b for b in bks if b["id"] not in used]
    while rest and sum(c["route"] == "swap" for c in calls) < 12:
        b = rest.pop(0)
        o = next((x for x in rest if x["project_id"] == b["project_id"]), None)
        if not o:
            continue
        rest.remove(o)
        st, js = L.web(f"/bookings/{b['id']}/swap", "owner", {"other_booking_id": o["id"], "reason": "trf1 swap"})[:2]
        calls.append(
            {
                "route": "swap",
                "id": b["id"],
                "status": st,
                "body": clean(js),
                "after": [booking(L, b["id"]), booking(L, o["id"])],
            }
        )
    stale = [c["id"] for c in calls if c["status"] < 300 for a in c["after"] if a["shown"] != a["flat"]]
    per = {r: sum(c["route"] == r and c["status"] < 300 for c in calls) for r in ("transfer", "swap")}
    return {"calls": calls, "ok": per, "stale_after": len(stale), "stale_ids": stale}


def lock(L) -> dict:
    """10 website swaps in flight while the company locks: each is whole (both bookings moved, both snapshots follow)
    or none (neither moved)."""
    tok = L.call("POST", "/api/auth/staff/login", body={"code": L.code, "phone": L.phone["owner"], "pin": PIN})[1]
    import os

    if not L.call("GET", "/api/emergency-lock", tok.get("access_token"))[1].get("set"):
        L.call("PUT", "/api/emergency-lock", tok.get("access_token"),
               {"password": os.environ["OWNER_BOOTSTRAP_PASSWORD"], "lock_code": LK, "unlock_code": UL})  # fmt: skip
    rest, pairs = pool(L), []
    while rest and len(pairs) < 10:
        b = rest.pop(0)
        o = next((x for x in rest if x["project_id"] == b["project_id"]), None)
        if o:
            rest.remove(o)
            pairs.append((b["id"], o["id"]))
    before = {x: L.db.bookings.find_one({"id": x})["flat_id"] for p in pairs for x in p}
    got = []

    def go(i, b, o):
        time.sleep(0.15 * i)  # staggered across the lock's own time (its code check), so some swaps land before it,
        t0 = time.time() - z  # some while it is being applied and some after
        got.append(L.web(f"/bookings/{b}/swap", "owner", {"other_booking_id": o, "reason": "locked swap"})[0])
        spans.append([round(t0, 2), round(time.time() - z, 2), got[-1]])

    th = [threading.Thread(target=go, args=(i, b, o)) for i, (b, o) in enumerate(pairs)]
    spans, z = [], time.time()
    [t.start() for t in th]
    time.sleep(0.3)
    locked = L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": LK})[0]
    lock_span = [0.3, round(time.time() - z, 2)]
    [t.join() for t in th]
    time.sleep(2)
    L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": UL})
    whole = none = partial = 0
    for b, o in pairs:
        nb, no = (L.db.bookings.find_one({"id": x}) for x in (b, o))
        moved = [nb["flat_id"] == before[o], no["flat_id"] == before[b]]
        shown = [booking(L, x)["shown"] == booking(L, x)["flat"] for x in (b, o)]
        whole += all(moved) and all(shown)
        none += not any(moved) and nb["flat_id"] == before[b] and no["flat_id"] == before[o]
        partial += not (all(moved) and all(shown)) and any(moved)
    return {"pairs": len(pairs), "lock_answer": locked, "lock_span_s": lock_span, "swap_spans_s": sorted(spans),
            "statuses": sorted(got), "whole": whole, "none": none, "partial": partial,
            "PASS": locked == 409 and partial == 0 and whole + none == len(pairs)}  # fmt: skip


def actions(L) -> dict:
    """AGR1: GET /api/bookings/{id}/actions for every booking of the company (ids sorted), + each one's billing rule."""
    calls = []
    for b in sorted(
        L.db.bookings.find({"company_id": L.home}, {"_id": 0, "id": 1, "billing_rule": 1, "status": 1}),
        key=lambda b: b["id"],
    ):
        st, js = L.call("GET", f"/api/bookings/{b['id']}/actions", L.tok["owner"])[:2]
        calls.append(
            {"route": "actions", "id": b["id"], "rule": b.get("billing_rule"), "status": st, "body": clean(js)}
        )
    return {"calls": calls, "n": len(calls)}


def cmp_actions(a) -> dict:
    B, A = (json.loads(Path(f).read_text())["calls"] for f in (a.base, a.db))
    res = {"compared": 0, "equal": 0, "only_agreement_signed_p5_first": 0, "other": []}
    for b, x in zip(B, A, strict=True):
        res["compared"] += 1
        d = diffs(x, b)
        if not d:
            res["equal"] += 1
        elif b["rule"] == "p5_first" and all("agreement_signed" in p and "correct" not in p for p in d):
            res["only_agreement_signed_p5_first"] += 1
        else:
            res["other"].append({"id": b["id"], "rule": b["rule"], "diff": d[:6]})
    res["PASS"] = not res["other"] and res["only_agreement_signed_p5_first"] > 0
    return res


def cmp(a) -> dict:
    B, A = (json.loads(Path(f).read_text())["calls"] for f in (a.base, a.db))
    res = {"compared": 0, "equal": 0, "only_display": 0, "other": []}
    for b, x in zip(B, A, strict=True):
        res["compared"] += 1
        d = [
            p for p in diffs(x, b) if not (p.split(":")[0].endswith(".id") and "transfer" in p.split(":")[0])
        ]  # new row ids
        if not d:
            res["equal"] += 1
        elif all((".flat_snapshot." in p and any(p.split(":")[0].endswith(k) for k in SHOW)) or p.split(":")[0].endswith(".shown")
                 for p in d):  # fmt: skip
            res["only_display"] += 1
        else:
            res["other"].append({"route": b["route"], "id": b["id"], "diff": d[:6]})
    res["PASS"] = not res["other"] and res["compared"] >= 20
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=("run", "lock", "actions", "cmp", "cmp_actions"))
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if a.part in ("cmp", "cmp_actions"):
        out = cmp(a) if a.part == "cmp" else cmp_actions(a)
    else:
        from tools._env import bind_db

        bind_db(a.db)
        L = setup(a)
        out = {"run": run, "lock": lock, "actions": actions}[a.part](L)
    Path(a.out).write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({k: v for k, v in out.items() if k != "calls"}, default=str)[:3000])


if __name__ == "__main__":
    main()
