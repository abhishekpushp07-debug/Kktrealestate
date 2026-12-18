"""phase-bkal3 Q-1573: the same L3 actions (transfer, swap, complete, refund pay) on the same bookings of identical
copies — one through the website, one through the owner-app (a third, website again, is the same-code control) — so
FIN golden can be compared.
python tools/lab/bkal3_fin.py --base --db --via web|app --out"""

import argparse
import json
from pathlib import Path

from bka5a_lab import setup
from bkal3_lab import pay_body, send


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--via", choices=("web", "app"), required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)
    L = setup(a)
    q = {"company_id": L.home, "status": "Active"}
    every = list(L.db.bookings.find(q, {"_id": 0, "id": 1, "project_id": 1, "block_id": 1}).sort("id", 1))
    clean = [b for b in every if not L.db.payments.count_documents({"booking_id": b["id"], "status": "Pending"})]
    bks = []
    for i in range(12):  # transfers on bookings without pending cheques (else the website refuses: PENDING_PAYMENTS)
        src = clean if i % 4 == 0 else every
        bks.append(next(b for b in src if b not in bks))
    used, out = {b["id"] for b in bks}, []
    for i, b in enumerate(bks):
        k = i % 4
        if k == 0:  # transfer: the tower's first available flat
            f = L.db.flats.find_one({"block_id": b["block_id"], "status": "Available"}, {"id": 1}, sort=[("id", 1)])
            if f:
                how = ("revise_agreement", "keep_agreement")[i // 4 % 2]
                out.append(send(L, a.via, "transfer", b["id"], {"new_flat_id": f["id"], "reason": "fin move",
                                                                "price_handling": how})[0])  # fmt: skip
        elif k == 1:  # swap with the next active booking of the project
            o = L.db.bookings.find_one({**q, "project_id": b["project_id"], "id": {"$nin": sorted(used)}}, {"id": 1},
                                       sort=[("id", 1)])  # fmt: skip
            if o:
                used.add(o["id"])
                out.append(send(L, a.via, "swap", b["id"], {"other_booking_id": o["id"], "reason": "fin swap"})[0])
        elif k == 2:
            out.append(send(L, a.via, "complete", b["id"], {})[0])
        else:  # the website cancel (on every copy), then the refund paid through `via`
            out.append(L.web(f"/bookings/{b['id']}/cancel", "owner", {"reason": "fin", "deduction": 0})[0])
            r = L.db.refunds.find_one({"booking_id": b["id"], "status": "Pending"}, {"id": 1})
            if r:
                out.append(send(L, a.via, "refund_pay", r["id"], pay_body(L) | {"reference": f"FIN{i}"})[0])
    for i, r in enumerate(L.db.refunds.find({"company_id": L.home, "status": "Pending", "booking_id": {"$nin": sorted(used)}},
                                            {"id": 1}).sort("id", 1).limit(3)):  # fmt: skip
        out.append(send(L, a.via, "refund_pay", r["id"], pay_body(L) | {"reference": f"FINR{i}"})[0])
    Path(a.out).write_text(json.dumps({"via": a.via, "bookings": [b["id"] for b in bks], "statuses": out}))
    print(json.dumps({"via": a.via, "statuses": out}))


if __name__ == "__main__":
    main()
