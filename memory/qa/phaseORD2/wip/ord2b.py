"""ORD2b (read-only, in process): ledger FIFO determinism, the 7 law cases, and the single-FIFO-key blast radius.
usage: cd /app/backend && DB_NAME=... MONGO_URL=... python ord2b.py OUT.json [--cases]"""

import asyncio
import hashlib
import json
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.getcwd())

KEYS = {
    "today": lambda d: d["posted_at"],  # ledger status FIFO as shipped (stable on read order)
    "posted_no": lambda d: (d["posted_at"], d.get("demand_number") or ""),
    "due_posted_no": lambda d: (d.get("due_date") or d.get("demand_date") or "", d["posted_at"], d.get("demand_number") or ""),  # fmt: skip
}


def fifo(ds, cash_paid, account_paid, key, cancelled=False):
    out, cum_c, cum_a = {}, 0, 0
    for d in sorted(ds, key=key):
        prev_c, prev_a = cum_c, cum_a
        cum_c += d["cash_demand_paise"]
        cum_a += d["account_demand_paise"]
        pc = min(max(cash_paid - prev_c, 0), d["cash_demand_paise"])
        pa = min(max(account_paid - prev_a, 0), d["account_demand_paise"])
        total, paid = d.get("total_demand_paise", d["cash_demand_paise"] + d["account_demand_paise"]), pc + pa
        st = "Paid" if total and paid >= total else "Partially Paid" if paid > 0 else "Open"
        if cancelled and st != "Paid":
            st = "Cancelled"
        out[d["id"]] = (st, d["cash_demand_paise"] - pc, d["account_demand_paise"] - pa)
    return out


async def main():
    from db import db
    from reports_powerful import fin3
    from services import clock
    from services import definitions as D

    out_path, cases = sys.argv[1], "--cases" in sys.argv
    day = clock.today()
    bks = await db.bookings.find({"deleted_at": None}, {"_id": 0}).to_list(None)
    R = Counter()
    sig, flips_by_bk, chg = hashlib.sha256(), {}, defaultdict(list)
    for b in sorted(bks, key=lambda b: b["id"]):
        ds = await db.demands.find({"booking_id": b["id"], "voided": {"$ne": True}}, {"_id": 0}).to_list(None)
        if not ds:
            continue
        s = b.get("summary") or {}
        cp, ap, canc = s.get("cash_paid_paise", 0), s.get("account_paid_paise", 0), b.get("status") == "Cancelled"
        sig.update((b["id"] + ":" + ",".join(d["id"] for d in ds)).encode())
        R["bookings"] += 1
        R["demands_without_total_field"] += sum("total_demand_paise" not in d for d in ds)
        R["demands"] += len(ds)
        g = Counter(d["posted_at"] for d in ds)
        ties = [p for p, n in g.items() if n > 1]
        if ties:
            R["bookings_with_posted_at_ties"] += 1
            R["tie_groups"] += len(ties)
            R["demands_in_tie_groups"] += sum(g[p] for p in ties)
            for p in ties:
                grp = [d["demand_number"] for d in ds if d["posted_at"] == p]
                R["tie_groups_read_order_==_bill_no_order"] += grp == sorted(grp)
        res = {k: fifo(ds, cp, ap, f, canc) for k, f in KEYS.items()}
        rev = fifo(list(reversed(ds)), cp, ap, KEYS["today"], canc)  # what the shipped key says if the read order flips
        for d in ds:
            st, oc, oa = res["today"][d["id"]]
            pp = d.get("paid_parts") or {}
            if d.get("status") != st or pp.get("cash_open_paise", oc) != oc or pp.get("account_open_paise", oa) != oa:
                R["stored_vs_replica_drift"] += 1
            for k in ("posted_no", "due_posted_no"):
                if res[k][d["id"]][0] != st:
                    R[f"{k}: status changes"] += 1
                    chg[k].append([b["booking_number"], d["demand_number"], st, res[k][d["id"]][0]])
                if res[k][d["id"]][1:] != (oc, oa):
                    R[f"{k}: per-bill open changes"] += 1
            if rev[d["id"]] != res["today"][d["id"]]:
                R["today_key: changes if read order reversed"] += 1
                flips_by_bk[b["booking_number"]] = flips_by_bk.get(b["booking_number"], 0) + 1
    R["demand_read_order_sha"] = sig.hexdigest()[:16]
    out = {"day": day.isoformat(), "R": R, "flip_bookings": flips_by_bk, "status_changes": chg}

    # blast radius of one key on FIN-3 (P5 + Account shares; other charges unchanged): bills from the ledger FIFO
    rows = [b for b in bks if b.get("status") not in ("Cancelled", "Draft")]
    dem, ex = await fin3._inputs([r["id"] for r in rows])
    blast = {}
    for kname in ("today", "posted_no", "due_posted_no"):
        tot, per, n_bk = Counter(), {}, 0
        for r in rows:
            ds = dem.get(r["id"], [])
            if not ds:
                continue
            s = r.get("summary") or {}
            oc = (ex.get(r["id"]) or {}).get("other_charges") or []
            bands0, bills0, _ = fin3._age(r, s, ds, oc, day, None, True)
            led = fifo(ds, s.get("cash_paid_paise", 0), s.get("account_paid_paise", 0), KEYS[kname])
            bands1 = Counter({k: v for k, v in bands0.items()})
            for share, col, unpaid in (("P5", 1, D.outstanding(s)["cash_paise"]), ("Account", 2, D.outstanding(s)["account_paise"])):  # fmt: skip
                for bl in bills0:
                    if bl["share"] == share:
                        bands1[bl["band"]] -= bl["open"]
                left = unpaid
                for d in sorted(D._live_demands(ds, None), key=KEYS[kname]):
                    o = min(led[d["id"]][col], left)
                    if o > 0:
                        bands1["Other bills" if not d.get("due_date") else D.band_of(d.get("due_date"), day)] += o
                        left -= o
                if left > 0:
                    bands1["Other bills"] += left
            dlt = {k: bands1[k] - bands0[k] for k in bands0 if bands1[k] != bands0[k]}
            if dlt:
                n_bk += 1
                per[r["booking_number"]] = dlt
            for k in bands0:
                tot[k] += bands1[k] - bands0[k]
        blast[kname] = {"bookings_band_moved": n_bk, "company_band_delta_paise": {k: v for k, v in tot.items() if v}, "per_booking": per}  # fmt: skip
    out["fin3_blast"] = blast

    if cases:
        want = ["BK-2526-3868", "BK-2526-3874", "BK-2526-3884", "BK-2526-3897", "BK-2627-3235", "BK-2627-3243", "BK-2627-3246"]  # fmt: skip
        cs = {}
        for r in rows:
            if r["booking_number"] not in want:
                continue
            s = r.get("summary") or {}
            ds = dem.get(r["id"], [])
            oc = (ex.get(r["id"]) or {}).get("other_charges") or []
            _, bills, _ = fin3._age(r, s, ds, oc, day, None, True)
            led = fifo(ds, s.get("cash_paid_paise", 0), s.get("account_paid_paise", 0), KEYS["today"])
            cs[r["booking_number"]] = {
                "summary": {k: v for k, v in s.items() if k.endswith("_paise") and v},
                "demands": [[d["demand_number"], d.get("due_date"), d["posted_at"][:19], d["cash_demand_paise"], d["account_demand_paise"], d.get("status"), led[d["id"]]] for d in sorted(ds, key=KEYS["today"])],  # fmt: skip
                "other_charges": [[l.get("name"), l.get("due_date"), (l.get("demanded_at") or "")[:10], l.get("demanded_paise"), l.get("paid_paise"), l.get("waived_paise")] for l in oc],  # fmt: skip
                "fin3_bills": [[b["share"], b["bill"], b["due_date"], b["open"], b["age"]] for b in bills],
            }
        out["cases"] = cs
    json.dump(out, open(out_path, "w"), default=str, indent=1)
    print(json.dumps({"R": R, "blast": {k: {kk: vv for kk, vv in v.items() if kk != "per_booking"} for k, v in blast.items()}}, default=str))  # fmt: skip


if __name__ == "__main__":
    asyncio.run(main())
