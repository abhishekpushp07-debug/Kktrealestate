"""FLK1 f3 probe (copy only): reports/v3/outstanding vs reports/outstanding-v2 read back to back, N pairs on a quiet copy
(Must 0 differences = the two reports agree), then N pairs while services.ledger.rebuild loops on one booking: each
difference is compared with that booking's own ledger udhar/jama (= the cause is the rebuild window).
python tools/lab/f3_probe.py --base URL --db DB --out F [--n 500]"""

import argparse
import json
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bka5a_lab import setup
from led1_probe import loop_rebuild

KEYS = ("udhar_paise", "jama_paise")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=500)
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)  # a copy only
    L = setup(a)
    tok = L.tok["admin"] if "admin" in L.tok else L.tok["owner"]

    def pair():
        new = L.call("GET", "/api/reports/v3/outstanding", tok)[1]
        dflt = new.get("defaults") or {}
        q = f"?from_date={dflt['period_from']}&to_date={dflt['period_to']}" if dflt.get("_default_period") else ""
        old = L.call("GET", "/api/reports/outstanding-v2" + q, tok)[1]
        same = [k for k in new["totals"] if k.endswith("_paise") and k in (old.get("totals") or {})]
        return {
            k: new["totals"][k] - old["totals"][k] for k in same if round(new["totals"][k]) != round(old["totals"][k])
        }

    top = next(L.db.ledger_entries.aggregate([{"$match": {"company_id": L.home}},
        {"$group": {"_id": "$booking_id", "u": {"$sum": "$udhar_paise"}, "j": {"$sum": "$jama_paise"}, "n": {"$sum": 1}}},
        {"$match": {"j": {"$gt": 0}}}, {"$sort": {"u": -1}}, {"$limit": 1}]))  # fmt: skip
    bid, own = top["_id"], {"udhar_paise": top["u"], "jama_paise": top["j"]}
    quiet = [pair() for _ in range(a.n)]
    stop, box = threading.Event(), {}
    t = threading.Thread(target=loop_rebuild, args=(bid, stop, box))
    t.start()
    busy = [pair() for _ in range(a.n)]
    stop.set()
    t.join()
    diffs = [d for d in busy if d]
    explained = [
        d
        for d in diffs
        if all(abs(d.get(k, 0)) in (0, own[k]) for k in KEYS)
        and set(d) <= set(KEYS) | {"outstanding_paise", "advance_paise"}
    ]
    import uow

    out = {"booking": bid, "booking_rows": top["n"], "booking_own": own, "txn": dict(uow.STATE),
           "quiet_pairs": a.n, "quiet_diffs": sum(1 for d in quiet if d), "quiet_examples": [d for d in quiet if d][:3],
           "busy_pairs": a.n, "rebuilds": box.get("n"), "busy_diffs": len(diffs), "busy_diffs_equal_to_booking": len(explained),
           "busy_examples": diffs[:3],
           "busy_diffs_within_booking": sum(1 for d in diffs if all(abs(d.get(k, 0)) <= own[k] for k in KEYS)), "busy_all": diffs}  # fmt: skip
    Path(a.out).write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps(out, default=str))


if __name__ == "__main__":
    main()
