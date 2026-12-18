"""phase-bka5a Q-1503 on two scratch copies of one lab copy (run by /root/ka/tools/bka5a_fin.sh, fake storage only):
- pay: the same 20 payments (same bookings, bodies, order) recorded on the website on copy W and on the app (after
  /unlock) on copy A — NEFT auto, UPI, P5 cash, cheques (one cleared, one bounced), one reversed; writes each booking's
  payments, ledger and demands (normalised);
- universal / fin: bka3c_fin's own (every Universal preset as the Owner; the FIN golden diffed by tools/fin_golden.py).
python tools/lab/bka5a_fin.py pay --base URL --db DB --via web|app --out F.json
python tools/lab/bka5a_fin.py universal --base URL --db DB --out F.json
python tools/lab/bka5a_fin.py cmp W.json A.json"""

import argparse
import json
import sys
import uuid
from datetime import UTC, date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bka3c_fin import canon, universal
from bka3c_lab import diffs, norm
from bka5a_lab import setup

TODAY = date.today().isoformat()


def pay(L, via) -> dict:
    q = {"company_id": L.home, "status": "Active", "booking_date": {"$lte": TODAY}}
    bks = list(
        L.db.bookings.find(q, {"_id": 0, "id": 1, "booking_number": 1, "cash_agreed_paise": 1}).sort("id", 1).limit(20)
    )
    out = {}
    for i, b in enumerate(bks):
        neft = {"payment_mode_id": L.modes["NEFT_RTGS"], "bank_account_id": L.bank,
                "instrument": {"number": f"FIN{i:03d}", "date": TODAY, "bank_name": "SBI"}}  # fmt: skip
        body = {"booking_id": b["id"], "payment_date": TODAY, "amount": 11000 + 100 * i}
        k = i % 6
        body |= ({**neft, "allocation": "auto"}, {**neft, "payment_mode_id": L.modes["UPI"]},
                 {"payment_mode_id": L.modes["CASH"], "payment_category": "Cash" if b.get("cash_agreed_paise") else "Account"},
                 {**neft, "payment_mode_id": L.modes["CHEQUE"]}, {**neft, "payment_mode_id": L.modes["CHEQUE"]},
                 {**neft, "payment_category": "Account"})[k]  # fmt: skip
        st, js, _ = L.app("/payments", "owner", body) if via == "app" else L.web("/payments", "owner", body)
        row = {"status": st, "code": js.get("code")}
        if st == 201 and k in (3, 4, 5):
            act, fb = (
                ("clear", {}),
                ("bounce", {"reason": "insufficient funds"}),
                ("reverse", {"reason": "wrong entry"}),
            )[k - 3]
            path = f"/payments/{js['id']}/{act}"
            row["follow"] = (L.app(path, "owner", fb) if via == "app" else L.web(path, "owner", fb))[0]
        m = {b["id"]: b["booking_number"]}
        for p in L.db.payments.find({"booking_id": b["id"]}, {"id": 1, "receipt_number": 1}):
            m[p["id"]] = p.get("receipt_number") or p["id"]
        out.setdefault("_ids", {}).update({k: v for k, v in m.items() if k != b["id"]})
        row["rows"] = {n: norm(sorted(L.db[n].find({"booking_id": b["id"]}, {"_id": 0, "idempotency_key": 0}),
                                      key=lambda r: json.dumps(r, default=str, sort_keys=True)), m)
                       for n in ("payments", "ledger_entries", "demands")}  # fmt: skip
        out[b["booking_number"]] = row
    return out


def cmp(w, a) -> dict:
    W, A = json.loads(Path(w).read_text()), json.loads(Path(a).read_text())
    W["pay"].pop("_ids", None), A["pay"].pop("_ids", None)
    d = diffs(W["pay"], A["pay"], "pay") + diffs(canon(W["universal"]), canon(A["universal"]), "universal")
    made = sum(1 for r in W["pay"].values() if r["status"] == 201)  # (after "_ids" is set aside)
    return {"PASS": not d and made > 0, "payments": made, "statuses": sorted({r["status"] for r in W["pay"].values()}),
            "universal_keys": len(W["universal"]), "differences": d[:200], "n_differences": len(d)}  # fmt: skip


def fin(w, a, w2, pw, pa) -> dict:
    """bka3c_fin's FIN golden diff, each copy's new payment ids written as their receipt numbers first (a list ordered
    by id then has one order on both copies)."""
    import gzip
    import tempfile

    from bka3c_fin import fin as fin3

    tmp = []
    for f, p in ((w, pw), (a, pa), (w2, pw)):
        ids = json.loads(Path(p).read_text())["pay"].get("_ids", {})
        with gzip.open(f) as g:
            t = g.read().decode()
        for k, v in ids.items():
            t = t.replace(k, v)
        o = tempfile.NamedTemporaryFile(suffix=".json.gz", delete=False)  # noqa: SIM115 (a path, closed at once)
        o.close()
        with gzip.open(o.name, "wt") as g:
            g.write(t)
        tmp.append(o.name)
    r = fin3(*tmp)
    r["PASS"] = not r["differences"] and not r["noise"]
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["pay", "universal", "cmp", "fin"])
    ap.add_argument("files", nargs="*")
    ap.add_argument("--base")
    ap.add_argument("--db")
    ap.add_argument("--via", choices=["web", "app"])
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.mode in ("cmp", "fin"):
        r = cmp(*a.files) if a.mode == "cmp" else fin(*a.files)
        print(json.dumps(r, indent=1, default=str))
        sys.exit(0 if r["PASS"] else 1)
    from tools._env import bind_db

    bind_db(a.db)
    L = setup(a)
    L.key = {w: L.link(w, f"bka5af-{w}-{uuid.uuid4().hex[:4]}") for w in ("owner",)} | L.key
    p = Path(a.out)
    o = json.loads(p.read_text()) if p.exists() else {}
    o[a.mode] = pay(L, a.via) if a.mode == "pay" else universal(L)
    o[f"{a.mode}_at"] = datetime.now(UTC).isoformat()
    p.write_text(json.dumps(o, indent=1, default=str))
    print(
        a.mode,
        a.via or "",
        {k: v.get("status") for k, v in o[a.mode].items() if k != "_ids"} if a.mode == "pay" else len(o[a.mode]),
    )


if __name__ == "__main__":
    main()
