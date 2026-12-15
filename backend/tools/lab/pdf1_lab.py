"""phase-pdf1 Q-1550 / Q-1552 on a live-like copy: the website's PDF routes on two servers over the SAME copy — before
(phase-bw1r, :8067) and after (phase-pdf1, :8068). Lab copy writes: PINs, rights ticks (the GET PDFs record their
verification code, the same on both).
- same: the BKA5b Q-1540 corpus (every Active booking × statement, cost sheet, allotment, first receipt, first demand
  letter, + 100 register documents) × Owner, Accounts, Sales (no finance.ledger.export), the one-project Partner:
  status equal; on 200 bytes equal (only a differing "Generated … IST" stamp would be ignored, and is reported).
- speed: median ms to the last byte of the statement PDF of a 100-line booking (topped up with small NEFT receipts on
  the copy), 20 tries, before and after.
python tools/lab/pdf1_lab.py same|speed --a URL --b URL --db DB --out F.json"""

import argparse
import json
import re
import statistics
import sys
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bka3c_lab import BookLab

PERSONS = ("owner", "accounts", "sales", "partner")
RIGHTS = ("finance.receipt.download", "finance.demand.export", "finance.ledger.export", "sales.booking.export",
          "documents.document.view")  # fmt: skip
STAMP = re.compile(rb"Generated \d{1,2} \w{3} \d{4} IST")
WEB = {"statement": "/bookings/{booking_id}/statement.pdf", "cost_sheet": "/bookings/{booking_id}/cost-sheet.pdf",
       "allotment": "/bookings/{booking_id}/allotment.pdf", "receipt": "/payments/{payment_id}/receipt.pdf",
       "demand_letter": "/bookings/{booking_id}/demands/{demand_id}/letter.pdf",
       "register": "/docgen/{doc_id}/download"}  # fmt: skip


def setup(a) -> BookLab:
    L = BookLab(a.a, a.db)
    L.db.users.update_many({"pin_phone": {"$regex": "^90000000"}}, {"$unset": {"pin_phone": ""}})
    L.people(PERSONS)
    for w in ("accounts", "partner"):
        L.tick(w, add=RIGHTS)
    L.tick("sales", add=tuple(r for r in RIGHTS if r != "finance.ledger.export"), drop=("finance.ledger.export",))
    return L


def jobs(L) -> list[tuple[str, dict]]:
    out = []
    for b in L.db.bookings.find({"company_id": L.home, "status": "Active"}, {"id": 1}).sort("id", 1):
        out += [(k, {"booking_id": b["id"]}) for k in ("statement", "cost_sheet", "allotment")]
        p = L.db.payments.find_one({"booking_id": b["id"]}, {"id": 1}, sort=[("id", 1)])
        d = L.db.demands.find_one({"booking_id": b["id"]}, {"id": 1}, sort=[("id", 1)])
        out += [("receipt", {"payment_id": p["id"]})] if p else []
        out += [("demand_letter", {"booking_id": b["id"], "demand_id": d["id"]})] if d else []
    docs = L.db.generated_documents.find({"company_id": L.home}, {"id": 1}).sort("id", 1).limit(100)
    return out + [("register", {"doc_id": x["id"]}) for x in docs]


def get(s, base, tok, kind, ids):
    r = s.get(base + "/api" + WEB[kind].format(**ids), headers={"Authorization": f"Bearer {tok}"}, timeout=300)
    head = {k: r.headers.get(k) for k in ("content-type", "content-disposition", "cache-control")}
    return r.status_code, r.content if r.status_code == 200 else r.json().get("code"), head


def same(a) -> dict:
    L = setup(a)
    J = jobs(L)

    def person(who):
        s, res = requests.Session(), {"pairs": 0, "ok200": 0, "bytes_equal": 0, "stamp_only": 0, "differ": [],
                                      "statuses": {}}  # fmt: skip
        for kind, ids in J:
            x, y = get(s, a.a, L.tok[who], kind, ids), get(s, a.b, L.tok[who], kind, ids)
            res["pairs"] += 1
            k = f"{kind} {x[0]}"
            res["statuses"][k] = res["statuses"].get(k, 0) + 1
            if x[0] != y[0] or x[2] != y[2] or (x[0] != 200 and x[1] != y[1]):
                res["differ"].append([kind, ids, x[0], y[0], x[2] != y[2]])
            elif x[0] == 200:
                res["ok200"] += 1
                if x[1] == y[1]:
                    res["bytes_equal"] += 1
                elif STAMP.sub(b"", x[1]) == STAMP.sub(b"", y[1]):
                    res["stamp_only"] += 1
                else:
                    res["differ"].append([kind, ids, "bytes", len(x[1]), len(y[1])])
        return who, res

    with ThreadPoolExecutor(4) as ex:
        R = dict(ex.map(person, PERSONS))
    n = sum(len(r["differ"]) for r in R.values())
    return {"jobs": len(J), "persons": R, "differ": n, "PASS": n == 0}


def speed(a) -> dict:
    L = setup(a)
    s = requests.Session()
    tops = list(L.db.ledger_entries.aggregate([{"$match": {"company_id": L.home}},
                                               {"$group": {"_id": "$booking_id", "n": {"$sum": 1}}},
                                               {"$sort": {"n": -1}}, {"$limit": 10}]))  # fmt: skip
    neft = L.db.payment_modes.find_one({"company_id": L.home, "code": "NEFT_RTGS", "is_active": True})["id"]
    bank = L.db.bank_accounts.find_one({"company_id": L.home, "is_active": True})["id"]
    for top in tops:
        while L.db.ledger_entries.count_documents({"booking_id": top["_id"]}) < 100:
            body = {"booking_id": top["_id"], "payment_date": date.today().isoformat(), "amount": 100,
                    "payment_mode_id": neft, "bank_account_id": bank, "payment_category": "Account",
                    "instrument": {"number": uuid.uuid4().hex[:10], "date": date.today().isoformat()}}  # fmt: skip
            st, _, _ = L.call("POST", "/api/payments", L.tok["owner"], body, hdr={"Idempotency-Key": uuid.uuid4().hex})
            if st not in (200, 201):
                break
        top["n"] = L.db.ledger_entries.count_documents({"booking_id": top["_id"]})
        if top["n"] >= 100:
            break
    out = {"booking_ledger_lines": top["n"]}
    for side, base in (("before", a.a), ("after", a.b)):
        ms = []
        for _ in range(20):
            t = time.perf_counter()
            st, body, _ = get(s, base, L.tok["owner"], "statement", {"booking_id": top["_id"]})
            ms.append(round((time.perf_counter() - t) * 1000, 1))
            assert st == 200, (side, st, body)
        out[side] = {"ms": ms, "median_ms": statistics.median(ms)}
    out["PASS"] = out["after"]["median_ms"] <= 3000
    out["PLAN"] = out["after"]["median_ms"] <= 1.5 * out["before"]["median_ms"]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=("same", "speed"))
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    R = globals()[a.part](a)
    Path(a.out).write_text(json.dumps(R, indent=1, default=str))
    print(json.dumps({k: v for k, v in R.items() if k != "persons"} | (
        {"persons": {w: {k: (len(v) if isinstance(v, list) else v) for k, v in r.items()}
                     for w, r in R["persons"].items()}} if "persons" in R else {}), default=str)[:4000])  # fmt: skip


if __name__ == "__main__":
    main()
