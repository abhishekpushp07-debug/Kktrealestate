"""phase-bkal2 Q-1573: the same L2 waiver actions on the same bookings of identical copies — one through the website,
one through the owner-app (a third, website again, is the same-code control) — so FIN golden can be compared.
python tools/lab/bkal2_fin.py --base --db --via web|app --out"""

import argparse
import json
from pathlib import Path

from bka5a_lab import setup
from bkal2_lab import do, req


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
    q = {"company_id": L.home, "status": "Active", "summary.account_due_paise": {"$gt": 200000}}
    bks = list(L.db.bookings.find(q, {"_id": 0, "id": 1}).sort("id", 1).limit(12))
    out = []
    for i, b in enumerate(bks):
        k = i % 4
        if k == 1:  # the Owner's own request: approved at once
            out.append(req(L, a.via, "owner", b["id"], 700, {"kind": "share", "share": "Account"})[0])
            continue
        st, js = req(L, a.via, "accounts", b["id"], 1000)
        out.append(st)
        if st != 201:
            continue
        verb = ("approve", None, "reject", "approve")[k]
        out.append(do(L, a.via, "owner", js["id"], verb)[0])
        if k == 3:
            out.append(do(L, a.via, "owner", js["id"], "cancel")[0])
    Path(a.out).write_text(json.dumps({"via": a.via, "bookings": [b["id"] for b in bks], "statuses": out}))
    print(json.dumps({"via": a.via, "statuses": out}))


if __name__ == "__main__":
    main()
