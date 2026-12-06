"""R0 (3S follow-up b): pay-then-read drill — N payments, each posted on one server and its booking ledger read
straight back on the OTHER server (and the same one). Any read that misses the just-saved receipt is a stale read.
Run via memory/qa/phaseR0/run_drill.sh (two private backends on a scratch copy, fake storage)."""

import json
import os
import sys
import time
import uuid
from datetime import date

import requests

A, B = sys.argv[1], sys.argv[2]
N = int(sys.argv[3]) if len(sys.argv) > 3 else 500
OUT = sys.argv[4] if len(sys.argv) > 4 else "/tmp/pay_read_drill.json"
BYPASS = os.environ["LOGIN_RATE_LIMIT_BYPASS_TOKEN"]


def login(base):
    r = requests.post(f"{base}/api/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]},
                      headers={"X-Rate-Limit-Bypass": BYPASS}, timeout=30)  # fmt: skip
    r.raise_for_status()
    return {"Authorization": f"Bearer {r.json()['access_token']}", "X-Rate-Limit-Bypass": BYPASS}


def main():
    ha, hb = login(A), login(B)
    modes = {
        m["code"]: m["id"]
        for m in requests.get(f"{A}/api/master/payment-modes?page_size=50", headers=ha, timeout=30).json()["items"]
    }
    acct = requests.get(f"{A}/api/master/bank-accounts?page_size=5", headers=ha, timeout=30).json()["items"][0]["id"]
    bks = requests.get(
        f"{A}/api/bookings", params={"status": "Active", "page_size": 100}, headers=ha, timeout=60
    ).json()["items"]
    stale, errors, lat = [], [], []
    for i in range(N):
        w, r_ = ((A, ha), (B, hb)) if i % 2 == 0 else ((B, hb), (A, ha))
        bk = bks[i % len(bks)]
        body = {"booking_id": bk["id"], "amount": 100 + i % 7, "payment_date": date.today().isoformat(),
                "payment_mode_id": modes["CASH"], "remarks": "pay-read drill", "allocation": "auto"}  # fmt: skip
        t0 = time.perf_counter()
        p = requests.post(
            f"{w[0]}/api/payments", json=body, headers={**w[1], "Idempotency-Key": str(uuid.uuid4())}, timeout=60
        )
        if p.status_code == 409:  # no P5 room on this booking (a correct rejection): pay the Account share by UPI
            ref = {"number": f"D{uuid.uuid4().hex[:8]}", "date": date.today().isoformat()}
            body |= {"payment_mode_id": modes["UPI"], "bank_account_id": acct, "instrument": ref}
            p = requests.post(
                f"{w[0]}/api/payments", json=body, headers={**w[1], "Idempotency-Key": str(uuid.uuid4())}, timeout=60
            )
        if p.status_code not in (200, 201):
            errors.append({"i": i, "status": p.status_code, "text": p.text[:200]})
            continue
        pid, rno = p.json()["id"], p.json()["receipt_number"]
        for server, h, side in ((r_[0], r_[1], "other"), (w[0], w[1], "same")):
            rows = (
                requests.get(f"{server}/api/bookings/{bk['id']}/ledger", headers=h, timeout=60).json().get("rows") or []
            )
            if not any(x.get("ref") == rno and (x.get("jama_paise") or 0) > 0 for x in rows):
                stale.append({"i": i, "side": side, "booking": bk["booking_number"], "rows": len(rows), "payment": pid})
        lat.append(round((time.perf_counter() - t0) * 1000))
        if i % 50 == 0:
            json.dump({"done": i + 1, "stale": len(stale), "errors": len(errors)}, open(OUT + ".state", "w"))
    lat.sort()
    res = {"n": N, "stale_reads": stale, "errors": errors[:20], "error_count": len(errors),
           "p95_ms": lat[int(len(lat) * 0.95) - 1] if lat else None}  # fmt: skip
    json.dump(res, open(OUT, "w"), indent=1)
    print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in res.items()}))


if __name__ == "__main__":
    main()
