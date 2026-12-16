"""Pocket R2: the money / audit / count outcome of a save race, as arm-independent signatures.
python -m tools.lab.save_race_check MONGO_URL DB RACE.json → prints JSON (per-booking signatures + count consistency)"""

import json
import sys
from collections import Counter

from pymongo import MongoClient

URL, DBN, RACE = sys.argv[1], sys.argv[2], sys.argv[3]
db = MongoClient(URL)[DBN]
with open(RACE) as fh:
    race = json.load(fh)


def sig(bid: str) -> dict:
    b = db.bookings.find_one({"id": bid}, {"_id": 0})
    pays = list(db.payments.find({"booking_id": bid, "deleted_at": None}, {"_id": 0, "amount_paise": 1}))
    led = list(db.ledger_entries.find({"booking_id": bid}, {"_id": 0}))
    acts = Counter(a["action"] for a in db.audit_logs.find({"entity_id": bid}, {"_id": 0, "action": 1}))
    return {
        "agreement": b["agreement_value_paise"], "p5": b["cash_agreed_paise"], "account": b["account_agreed_paise"],
        "status": b.get("status"), "receipts": sorted(p["amount_paise"] for p in pays),
        "ledger_n": len(led), "ledger_debit": sum(x.get("debit_paise") or 0 for x in led),
        "ledger_credit": sum(x.get("credit_paise") or 0 for x in led), "audit": dict(sorted(acts.items())),
    }  # fmt: skip


def counts_ok() -> list:
    bad = []
    for blk in db.blocks.find({}, {"_id": 0, "id": 1, "unit_counts": 1}):
        c = Counter(f["status"].lower() for f in db.flats.find({"block_id": blk["id"], "is_active": {"$ne": False}},
                                                              {"_id": 0, "status": 1}))  # fmt: skip
        uc = {k: v for k, v in (blk.get("unit_counts") or {}).items() if k != "total" and v}
        if uc != {k: v for k, v in c.items() if v}:
            bad.append({"block": blk["id"], "stored": uc, "flats": dict(c)})
    return bad


def dups(coll: str, field: str) -> int:
    """Numbers used twice in one company (MC1d: numbering is per company)."""
    pipe = [{"$match": {field: {"$type": "string"}}}, {"$group": {"_id": ["$company_id", f"${field}"], "n": {"$sum": 1}}},
            {"$match": {"n": {"$gt": 1}}}, {"$count": "d"}]  # fmt: skip
    return next(iter(db[coll].aggregate(pipe)), {}).get("d", 0)


def run_of(nums: list[str]) -> bool:
    """The race's numbers are one unbroken run (no gap, no duplicate)."""
    n = sorted(int(x.rsplit("-", 1)[-1].rsplit("/", 1)[-1]) for x in nums)
    return bool(n) and n == list(range(n[0], n[0] + len(n)))


made = race["bookings"]
sigs = Counter(json.dumps(sig(b), sort_keys=True) for b in made)
bnums = [b["booking_number"] for b in db.bookings.find({"id": {"$in": made}}, {"_id": 0, "booking_number": 1})]
rnums = [p["receipt_number"] for p in db.payments.find({"booking_id": {"$in": race.get("receipt_bookings", made)}, "receipt_number": {"$type": "string"}},
                                                       {"_id": 0, "receipt_number": 1})]  # fmt: skip
since = min((b.get("created_at") for b in db.bookings.find({"id": {"$in": made}}, {"created_at": 1})), default="")
no_co = {c: db[c].count_documents({"created_at": {"$gte": since}, "company_id": None})
         for c in ("bookings", "payments", "ledger_entries", "demands", "audit_logs")} if since else {}  # fmt: skip
print(json.dumps({"bookings": len(made), "distinct_signatures": len(sigs), "signatures": sigs.most_common(),
                  "unit_counts_mismatch": counts_ok()[:5],
                  "booking_numbers": {"n": len(bnums), "unique": len(set(bnums)), "one_run": run_of(bnums),
                                      "dups_in_db": dups("bookings", "booking_number")},
                  "receipt_numbers": {"n": len(rnums), "unique": len(set(rnums)), "one_run": run_of(rnums),
                                      "dups_in_db": dups("payments", "receipt_number")},
                  "new_rows_without_company": no_co}))  # fmt: skip
