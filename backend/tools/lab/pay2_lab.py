"""PAY2 lab (12.0.2) Q-1640 on one fresh copy: 20 tries per allocation mode per surface (website POST /api/payments,
owner-app POST /owner-app/v1/sales/payments) — 10 with a future payment_date, 10 dated before the booking — on AFTER
(pay2): all refused, 0 payments written. BEFORE (main) is tried 2x per mode/surface with a future date: evidence only."""

import argparse
import json
import sys
import uuid
from datetime import date, timedelta

from bka5a_lab import book_pairs, setup

FUTURE, DAYS = (date.today() + timedelta(days=1)).isoformat(), ("2099-01-01",)


def body(L, b, alloc, d):
    x = {"booking_id": b["id"], "amount": 1000, "payment_date": d, "payment_mode_id": L.modes["NEFT_RTGS"], "bank_account_id": L.bank,
         "instrument": {"number": "PAY2" + uuid.uuid4().hex[:8].upper()}, "allocation": alloc}  # fmt: skip
    return x | ({"payment_category": "Account"} if alloc == "manual" else {})


def tries(L, b, n_future, n_before) -> dict:
    out = {}
    for surface in ("web", "app"):
        for alloc in ("auto", "manual"):
            before = L.db.payments.count_documents({"booking_id": b["id"]})
            dates = [FUTURE if i % 2 else DAYS[0] for i in range(n_future)] + [
                (date.fromisoformat(b["booking_date"]) - timedelta(days=1 + i)).isoformat() for i in range(n_before)
            ]
            st = {}
            for d in dates:
                s, js, _ = (L.web if surface == "web" else L.app)("/payments", "owner", body(L, b, alloc, d))
                k = f"{s} {js.get('code')} {str(js.get('detail'))[:60]}"
                st[k] = st.get(k, 0) + 1
            out[f"{surface}/{alloc}"] = {
                "tries": len(dates),
                "answers": st,
                "written": L.db.payments.count_documents({"booking_id": b["id"]}) - before,
            }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=0)
    ap.add_argument("--part", choices=("before", "after"), required=True)
    a = ap.parse_args()
    L = setup(a)
    bk = book_pairs(L, 1)[0]["w"]
    n = (10, 10) if a.part == "after" else (2, 0)  # BEFORE: 2 future-dated tries per mode/surface, evidence only
    R = {
        "tree": a.part,
        "booking": bk.get("booking_number"),
        "tries": tries(L, L.db.bookings.find_one({"id": bk["id"]}, {"_id": 0}), *n),
    }
    R["PASS"] = all(v["written"] == 0 and all(k.startswith("422 ") for k in v["answers"]) for v in R["tries"].values())
    json.dump(R, open(a.out, "w"), indent=1)
    print(json.dumps({"PASS": R["PASS"]}))
    sys.exit(0)


if __name__ == "__main__":
    main()
