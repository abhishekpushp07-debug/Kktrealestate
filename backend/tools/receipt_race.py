"""R0 race drill: N receipts posted at once, split across two servers (half P5 mode, half UPI); the invoice and
P5 series must stay gap-free with no duplicates, and each document must render ≤ 800 ms / ≤ 300 KB."""

import concurrent.futures as cf
import json
import os
import sys
import time
import uuid
from datetime import date

import requests

A, B, N, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
BY = {"X-Rate-Limit-Bypass": os.environ["LOGIN_RATE_LIMIT_BYPASS_TOKEN"]}


def login(base):
    r = requests.post(
        f"{base}/api/auth/login",
        json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]},
        headers=BY,
        timeout=30,
    )
    return {"Authorization": f"Bearer {r.json()['access_token']}", **BY}


def main():
    H = {A: login(A), B: login(B)}
    g = lambda p, **k: requests.get(f"{A}/api{p}", headers=H[A], params=k, timeout=60).json()  # noqa: E731
    modes = {m["code"]: m["id"] for m in g("/master/payment-modes", page_size=50)["items"]}
    acct = g("/master/bank-accounts", page_size=10)["items"][0]["id"]
    bk = g("/bookings", status="Active", page_size=5)["items"][0]

    def pay(i):
        srv = A if i % 2 else B
        body = {
            "booking_id": bk["id"],
            "amount": 500 + i,
            "payment_date": date.today().isoformat(),
            "allocation": "auto",
            "remarks": "race drill",
        }
        if i % 4 < 2:
            body["payment_mode_id"] = modes["CASH"]
        else:
            body |= {
                "payment_mode_id": modes["UPI"],
                "bank_account_id": acct,
                "instrument": {"number": f"R{uuid.uuid4().hex[:8]}", "date": date.today().isoformat()},
            }
        return requests.post(
            f"{srv}/api/payments", json=body, headers={**H[srv], "Idempotency-Key": str(uuid.uuid4())}, timeout=60
        )

    with cf.ThreadPoolExecutor(N) as ex:
        rs = list(ex.map(pay, range(N)))
    ok = [r.json() for r in rs if r.status_code in (200, 201)]
    nums, perf = [], []
    for p in ok:
        nums.append(g(f"/payments/{p['id']}/document/meta")["number"])
        t0 = time.perf_counter()
        pdf = requests.get(f"{B}/api/payments/{p['id']}/document", headers=H[B], timeout=60)
        perf.append((round((time.perf_counter() - t0) * 1000), len(pdf.content), pdf.status_code))
    audit = g("/doc-series/audit")
    ms = sorted(x[0] for x in perf)
    res = {"posted": len(ok), "failed": [r.text[:150] for r in rs if r.status_code not in (200, 201)], "unique_numbers": len(set(nums)),
           "broken_series": audit["broken"], "p95_ms": ms[int(len(ms) * 0.95) - 1] if ms else None, "max_bytes": max((x[1] for x in perf), default=0),
           "non_200": [x for x in perf if x[2] != 200]}  # fmt: skip
    json.dump(res, open(OUT, "w"), indent=1)
    print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in res.items()}))
    sys.exit(0 if res["posted"] == N and res["unique_numbers"] == N and not res["broken_series"] else 1)


if __name__ == "__main__":
    main()
