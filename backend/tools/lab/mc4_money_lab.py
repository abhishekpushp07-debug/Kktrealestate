"""MC4-c lab: book one free flat with "Include" and one with "Ignore" for a Standard English company (through the API,
as the wizard does), plus a cash receipt each, so the Q-210 / Q-211 tie-outs cover both options.

python tools/lab/mc4_money_lab.py --base http://localhost:8031 --who TS7303:9876573003:582913"""

import argparse
import json
import sys
from datetime import date
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.lab.mc3_seed import ERRORS, Api, items  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://localhost:8001")
    ap.add_argument("--who", required=True)
    ap.add_argument("--p5-share", type=float, default=0.25)
    x = ap.parse_args()
    code, phone, pin = x.who.split(":")
    r = requests.post(f"{x.base}/api/auth/staff/login", json={"code": code, "phone": phone, "pin": pin}, timeout=60)
    a = Api(x.base, r.json()["access_token"])
    custs = items(a.call("GET", "/customers", page_size=50))
    plan = items(a.call("GET", "/master/payment-plans", page_size=50))[0]
    modes = {m["code"]: m for m in items(a.call("GET", "/master/payment-modes"))}
    out = []
    for i, choice in enumerate(("include", "ignore")):
        free = [f for f in items(a.call("GET", "/flats", page_size=100)) if f.get("status") == "Available"]
        f = free[0]
        cost = a.call("GET", f"/flat-cost/{f['id']}") or {}
        if not cost.get("ready"):
            a.call(
                "PUT",
                f"/flat-cost/{f['id']}",
                {"flat": {"mode": "per_sqft", "rate": 4200}, "version": cost.get("version")},
            )
            cost = a.call("GET", f"/flat-cost/{f['id']}") or {}
        prev = a.call("POST", f"/flat-cost/{f['id']}/price", {"discount_mode": "total", "discount_total": 0, "p5": 0})
        fv = prev["total_before_gst"]
        card = {
            "discount_mode": "total",
            "discount_total": 0,
            "p5": round(fv * x.p5_share),
            "cash_in_agreement": choice,
        }
        b = a.call("POST", "/bookings", {"flat_id": f["id"], "customer_id": custs[i % len(custs)]["id"],
                                         "payment_plan_id": plan["id"], "booking_date": str(date.today()),
                                         "price": card})  # fmt: skip
        if not b:
            break
        a.call("POST", "/payments", {"booking_id": b["id"], "against": "FLAT_VALUE", "payment_category": "Cash",
                                     "allocation": "auto", "amount": 25000, "payment_date": str(date.today()),
                                     "payment_mode_id": modes["CASH"]["id"], "bank_account_id": None,
                                     "instrument": None})  # fmt: skip
        g = a.call("GET", f"/bookings/{b['id']}")
        out.append({"choice": choice, "booking": b["id"], "cash_in_agreement": g.get("cash_in_agreement"),
                    "cash": g["cash_agreed_paise"], "account": g["account_agreed_paise"],
                    "three_totals": g.get("three_totals")})  # fmt: skip
    print(json.dumps({"bookings": out, "errors": ERRORS}, indent=1))
    return 1 if ERRORS else 0


if __name__ == "__main__":
    sys.exit(main())
