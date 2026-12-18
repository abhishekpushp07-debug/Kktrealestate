"""LOAN1 twins (copy only): the same loan-schedule script on a copy served by the old code and one served by LOAN1:
create a loan → generate its schedule → mark row 1 and 2 done → regenerate → a hand schedule → regenerate from the
terms. Every answer's status and the loan's repayment rows (ids, timestamps masked) are written out for comparison.
python tools/lab/loan1_twin.py --base URL --db DB --out F"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bka5a_lab import TODAY, setup

MASK = {"id", "_id", "created_at", "updated_at", "done_at", "done_by", "loan_id", "company_id", "marked_by"}


def rows(L, lid):
    got = L.db.loan_repayments.find({"loan_id": lid}, {"_id": 0}).sort([("n", 1), ("done", 1)])
    return [{k: v for k, v in r.items() if k not in MASK} for r in got]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)  # a copy only
    L = setup(a)
    tok, out = L.tok["owner"], {"statuses": [], "rows": []}
    st, loan, _ = L.call("POST", "/api/project-loans", tok, {"bank": "Twin Bank", "account_no": "TW0001", "sanction_amount": 1200000,
                                                              "sanction_date": "2026-01-15", "interest_pa": 9.5, "tenure_months": 12})  # fmt: skip
    lid = loan["id"]
    steps = [("PUT", f"/api/project-loans/{lid}/schedule", {"rows": None})]
    for st_, path, body in steps:
        out["statuses"].append(L.call(st_, path, tok, body)[0])
    out["rows"].append(rows(L, lid))
    for n in (1, 2):
        r = L.db.loan_repayments.find_one({"loan_id": lid, "n": n})
        out["statuses"].append(L.call("POST", f"/api/project-loans/{lid}/repayments/{r['id']}/done", tok,
                                      {"paid_on": TODAY, "amount": r["amount_paise"] / 100, "reference": f"TW{n}"})[0])  # fmt: skip
    for body in (
        {"rows": None},
        {"rows": [{"due_date": "2027-03-01", "amount": 50000}, {"due_date": "2027-04-01", "amount": 60000}]},
        {"rows": None},
    ):
        out["statuses"].append(L.call("PUT", f"/api/project-loans/{lid}/schedule", tok, body)[0])
        out["rows"].append(rows(L, lid))
    out["status"] = st
    Path(a.out).write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({"statuses": out["statuses"], "row_sets": [len(x) for x in out["rows"]]}))


if __name__ == "__main__":
    main()
