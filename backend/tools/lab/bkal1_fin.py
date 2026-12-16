"""phase-bkal1 Q-1573: the same L1 lifecycle actions on the same bookings of two identical copies — one through the
website, one through the owner-app — so FIN golden can be compared (a third copy, website again, is the same-code
control). python tools/lab/bkal1_fin.py --base --db --via web|app --out"""

import argparse
import json
from datetime import date, timedelta
from pathlib import Path

from bka5a_lab import setup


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
    call = L.web if a.via == "web" else L.app
    signed = (date.today() - timedelta(days=5)).isoformat()
    bks = list(
        L.db.bookings.find({"company_id": L.home, "status": "Active", "agreement_signed": {"$ne": True}}, {"_id": 0})
        .sort("id", 1)
        .limit(12)
    )
    out = []
    for i, b in enumerate(bks):
        bid, k = b["id"], i % 4
        if k in (0, 1):
            out.append(
                call(f"/bookings/{bid}/agreement-signed", "owner", {"mode": "In person", "signed_on": signed})[0]
            )
        if k == 1:
            fix = {"signed_on": (date.today() - timedelta(days=3)).isoformat(), "reason": "date fixed"}
            out.append(call(f"/bookings/{bid}/agreement-signed/correct", "owner", fix)[0])
        if k == 2 and b.get("other_charges"):
            out.append(
                call(f"/bookings/{bid}/other-charges/demand", "owner", {"line_id": b["other_charges"][0]["line_id"]})[0]
            )
        if k == 3:
            out.append(call(f"/bookings/{bid}/cancel", "owner", {"reason": "fin cancel", "refund": 0})[0])
    Path(a.out).write_text(json.dumps({"via": a.via, "bookings": [b["id"] for b in bks], "statuses": out}))
    print(json.dumps({"via": a.via, "statuses": out}))


if __name__ == "__main__":
    main()
