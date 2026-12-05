import uuid
from _h3j import SGH, NEFT, TODAY, P5_MODE, admin, free_flat, book, cancel  # noqa: F401


def test_bills_per_share_and_receipts():
    c = admin(); f = free_flat(c, SGH, need_cost=True)
    b = book(c, f["id"], "bills", {"p5": 2000000})
    try:
        bk = c.get(f"/bookings/{b['id']}").json(); pr = bk["pricing"]["price"]
        P5, ACC, GST = pr["total_p5"], pr["account"], pr["gst_account"]["amount"]
        cum = 0
        for d in bk["demands"]:
            cum += d["percent"]
            assert d["cash_demand"] == round(P5 * d["percent"] / 100), d
            assert abs(d["account_demand"] - ACC * d["percent"] / 100) <= 1, d
        names = {o["code"] for o in bk["other_charges"]}
        assert names <= {"AGR_GST"}, names   # no separate parking/maintenance/other bills
        g = [o for o in bk["other_charges"] if o["code"] == "AGR_GST"][0]
        assert abs(g["demanded"] - GST * cum / 100) <= 2, (g["demanded"], GST, cum)
        first = bk["demands"][0]
        H = lambda: {"Idempotency-Key": f"tscheck-{uuid.uuid4().hex}"}
        # P5 receipt larger than the P5 bill, no payment_category: only P5 lines, excess = P5 advance
        amt = first["cash_demand"] + 5000
        r = c.post("/payments", headers=H(), json={"booking_id": b["id"], "amount": amt, "payment_date": TODAY,
                   "payment_mode_id": P5_MODE, "allocation": "auto", "remarks": "tscheck-3j-bills"})
        assert r.status_code == 201, r.text
        al = r.json()["allocations"]
        assert al and all(a["kind"] != "OTHER_CHARGE" and a["category"] == "Cash" for a in al), al
        s0 = c.get(f"/bookings/{b['id']}").json()["summary"]
        assert s0["account_paid"] == 0 and (s0.get("other_charges_paid") or 0) == 0, s0
        # manual P5 allocation to the GST line is refused
        g = [o for o in bk["other_charges"] if o["code"] == "AGR_GST"][0]
        r = c.post("/payments", headers=H(), json={"booking_id": b["id"], "amount": 1000, "payment_date": TODAY,
                   "payment_mode_id": P5_MODE, "against": "OTHER_CHARGE", "other_charge_line_id": g["line_id"], "remarks": "tscheck-3j-bills"})
        assert r.status_code == 422 and r.json().get("code") == "P5_NOT_FOR_ACCOUNT", r.text
        # bank receipt settles Account + GST, never P5
        bank = c.get("/master/bank-accounts").json()["items"][0]["id"]
        r = c.post("/payments", headers=H(), json={"booking_id": b["id"], "amount": first["account_demand"], "payment_date": TODAY,
                   "payment_mode_id": NEFT, "payment_category": "Account", "bank_account_id": bank, "allocation": "auto",
                   "instrument": {"number": "TSCHK" + uuid.uuid4().hex[:6], "date": TODAY}, "remarks": "tscheck-3j-bills"})
        assert r.status_code == 201, r.text
        al = r.json()["allocations"]
        assert al and all(a["category"] != "Cash" for a in al), al
        s = c.get(f"/bookings/{b['id']}").json()["summary"]
        assert s["cash_paid"] == s0["cash_paid"], s
        assert abs(s["account_paid"] + (s.get("other_charges_paid") or 0) - first["account_demand"]) <= 1, s
    finally:
        cancel(c, b["id"])
