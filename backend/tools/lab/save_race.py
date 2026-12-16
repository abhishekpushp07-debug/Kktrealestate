"""Pocket R2 drill: N booking saves + N receipts at once against one server (replica set, strict transactions), so
every save's audit trail hits the shared report-refresh stamp together. Prints errors by status and the money/audit
outcome: python -m tools.lab.save_race BASE N OUT.json"""

import concurrent.futures as cf
import json
import os
import sys
import uuid
from datetime import date

import requests

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from tests.flat_claims import own_flats

BASE, N, OUT = sys.argv[1], int(sys.argv[2]), sys.argv[3]
API = f"{BASE}/api"
BY = {"X-Rate-Limit-Bypass": os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", "")}


def main():
    r = requests.post(f"{API}/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]},
                      headers=BY, timeout=30)  # fmt: skip
    H = {"Authorization": f"Bearer {r.json()['access_token']}", **BY}
    flats = own_flats(API, H, N) + own_flats(API, H, N)  # a tower holds ≤ 50 per floor
    cust = requests.get(f"{API}/customers", headers=H, params={"page_size": 50}, timeout=30).json()["items"]
    mode = next(m for m in requests.get(f"{API}/master/payment-modes", headers=H, timeout=30).json()["items"]
                if m["code"] == "CASH")  # fmt: skip
    today = date.today().isoformat()
    for f in flats:  # 3J: a new booking is priced from the flat's Flat cost — cost each flat at its list price
        fc = requests.get(f"{API}/flat-cost/{f['id']}", headers=H, timeout=30).json()
        line = {"mode": "fixed", "rate": None, "amount": round(float(f["price"]))}
        body = {"flat": line, "parking": None, "maintenance": None, "others": [], "version": fc.get("version")}
        requests.put(f"{API}/flat-cost/{f['id']}", json=body, headers=H, timeout=30).raise_for_status()

    def book(i):
        f = flats[i]
        p5 = round(float(f["price"]) * 0.6)
        body = {"flat_id": f["id"], "customer_id": cust[i % len(cust)]["id"], "booking_date": today,
                "price": {"discount_mode": "total", "discount_total": 0, "p5": p5}, "remarks": "R2 save race"}  # fmt: skip
        x = requests.post(
            f"{API}/bookings", json=body, headers={**H, "Idempotency-Key": str(uuid.uuid4())}, timeout=120
        )
        return x.status_code, (x.json() if x.status_code in (200, 201) else x.text[:300])

    seed = [book(N + i) for i in range(N)]  # bookings the concurrent receipts land on
    ok_seed = [b for s, b in seed if s in (200, 201)]

    def pay(b):
        body = {"booking_id": b["id"], "payment_category": "Cash", "amount": 1000, "payment_date": today,
                "payment_mode_id": mode["id"], "allocation": "auto", "remarks": "R2 save race"}  # fmt: skip
        x = requests.post(
            f"{API}/payments", json=body, headers={**H, "Idempotency-Key": str(uuid.uuid4())}, timeout=120
        )
        return x.status_code, (x.json() if x.status_code in (200, 201) else x.text[:300])

    with cf.ThreadPoolExecutor(2 * N) as ex:
        saves = [ex.submit(book, i) for i in range(N)] + [ex.submit(pay, b) for b in ok_seed]
        res = [f.result() for f in saves]
    codes: dict = {}
    for s, _ in res:
        codes[str(s)] = codes.get(str(s), 0) + 1
    made = [b for s, b in res[:N] if s in (200, 201)]
    out = {"n": N, "seeded": len(ok_seed), "codes": codes, "errors": [b for s, b in res if s >= 500][:5],
           "seed_fail": [b for s, b in seed if s not in (200, 201)][:2],
           "bookings": sorted(b["id"] for b in made), "receipt_bookings": [b["id"] for b in ok_seed],
           "receipts_ok": sum(1 for s, _ in res[N:] if s in (200, 201))}  # fmt: skip
    with open(OUT, "w") as fh:
        json.dump(out, fh)
    print(json.dumps({k: v for k, v in out.items() if k != "bookings"}))


if __name__ == "__main__":
    main()
