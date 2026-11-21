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
        r = c.post("/payments", headers=H(), json={"booking_id": b["id"], "amount": first["cash_demand"], "payment_date": TODAY,
                   "payment_mode_id": P5_MODE, "allocation": "auto", "remarks": "tscheck-3j-bills"})
        assert r.status_code == 201, r.text
        bank = c.get("/master/bank-accounts").json()["items"][0]["id"]
        r = c.post("/payments", headers=H(), json={"booking_id": b["id"], "amount": first["account_demand"], "payment_date": TODAY,
                   "payment_mode_id": NEFT, "payment_category": "Account", "bank_account_id": bank, "allocation": "auto",
                   "instrument": {"number": "TSCHK" + uuid.uuid4().hex[:6], "date": TODAY}, "remarks": "tscheck-3j-bills"})
        assert r.status_code == 201, r.text
        b2 = c.get(f"/bookings/{b['id']}").json(); s = b2["summary"]
        assert s["cash_paid"] == first["cash_demand"] and s["account_paid"] == first["account_demand"], {k: s[k] for k in ("cash_paid", "account_paid")}
        d1 = [d for d in b2["demands"] if d["installment_seq"] == 1][0]
        assert d1["paid"] == first["total_demand"], d1
    finally:
        cancel(c, b["id"])
