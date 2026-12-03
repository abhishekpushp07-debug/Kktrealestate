"""MC4 tie-outs over every booking of the Standard English companies in a database.
Q-211 band: the Cash band's total (API) == the sum of that booking's live cash receipts (database).
Q-210 money: agreement value / GST base / 10 % cap base follow the booking's choice (Include = Account + Cash, Ignore = Account).

python tools/lab/mc4_tieouts.py --base http://localhost:8031 --db kkt_wt_src --who TS7303:9876573003:582913 [--who …]"""

import argparse
import json
import os
import sys
from pathlib import Path

import httpx
from pymongo import MongoClient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from services.cash_band import DEAD  # noqa: E402
from tools.isolation_proof import sign_in  # noqa: E402


def band_ties(c, db, cid):
    bad, n = [], 0
    for b in db.bookings.find({"company_id": cid}, {"_id": 0, "id": 1}):
        want = sum(p["amount_paise"] for p in db.payments.find(
            {"company_id": cid, "booking_id": b["id"], "payment_mode_code": "CASH", "is_active": {"$ne": False}},
            {"_id": 0, "amount_paise": 1, "status": 1}) if p.get("status") not in DEAD)  # fmt: skip
        got = c.get(f"/api/bookings/{b['id']}/cash-band").json()
        n += 1
        if not got.get("enabled") or got["cash_paise"] != want:
            bad.append({"booking": b["id"], "band": got.get("cash_paise"), "receipts": want})
    return n, bad


def money_ties(c, db, cid):
    from services import cash_in_agreement as CIA

    bad, n = [], 0
    for b in db.bookings.find({"company_id": cid, "cash_in_agreement": {"$exists": True}}, {"_id": 0}):
        n += 1
        if err := CIA.disagreement(b):
            bad.append({"booking": b["id"], **err})
    return n, bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://localhost:8001")
    ap.add_argument("--db", default=os.environ.get("DB_NAME"))
    ap.add_argument("--who", action="append", required=True)
    ap.add_argument("--out")
    x = ap.parse_args()
    from tools._env import bind_db

    bind_db(x.db)
    db = MongoClient(os.environ["MONGO_URL"])[x.db]
    rep = {}
    for w in x.who:
        me = sign_in(x.base.rstrip("/"), db, w)
        with httpx.Client(base_url=x.base.rstrip("/"), headers=me.h, timeout=60) as c:
            n, bad = band_ties(c, db, me.cid)
            m, mbad = money_ties(c, db, me.cid)
        rep[w.split(":")[0]] = {"q211_bookings": n, "q211_disagree": bad, "q210_bookings": m, "q210_disagree": mbad}
        print(
            f"{w.split(':')[0]}: Q-211 {n} bookings, {len(bad)} disagree · Q-210 {m} bookings with a choice, {len(mbad)} disagree"
        )
    if x.out:
        Path(x.out).write_text(json.dumps(rep, indent=1))
    return 0 if all(not r["q211_disagree"] and not r["q210_disagree"] for r in rep.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
