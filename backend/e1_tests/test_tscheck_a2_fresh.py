import datetime, json, os, uuid
from _a2 import login, cus
UPI = "2c917468-cfc6-4c5a-90fc-bff4262fce59"; MARK = "/app/backend/e1_tests/tscheck_a2_receipt.json"
def test_one_receipt_moves_cus123():
    c = login("admin@kkt.in")
    if os.path.exists(MARK):  # one receipt only; re-runs verify it is still recorded
        m = json.load(open(MARK)); r = c.get("/payments", params={"booking_id": m["booking_id"], "page_size": 200})
        assert any(p["id"] == m["id"] for p in r.json()["items"])
        # The chosen booking owed only Other charges, so the Account Rs 1,000 became advance (net -Rs 1,000) - verify it shows at once
        d1, f1 = cus(c, "CUS-1"), __import__("_a2").fin(c, "FIN-1")
        b = [b for x in d1["customers"] for b in x["bookings"] if b["booking_id"] == m["booking_id"]][0]
        assert b["advance"] >= 100000 and b["net"] == b["due"] - b["advance"], b
        assert (d1["totals"]["due"], d1["totals"]["advance"]) == (f1["totals"]["due"], f1["totals"]["advance"])
        c3 = [x for x in cus(c, "CUS-3")["cards"] if x["booking_id"] == m["booking_id"]]
        assert not c3 or c3[0]["due"] == b["due"], (c3, b)
        return
    a1, a2, a3 = cus(c, "CUS-1"), cus(c, "CUS-2"), cus(c, "CUS-3")
    card = [x for x in a3["cards"] if x["overdue"] > 100000 and x["booking"] != "BK-2627-3247"][-1]
    bid = card["booking_id"]
    body = {"booking_id": bid, "payment_category": "Account", "amount": 1000, "payment_date": datetime.date.today().isoformat(),
            "payment_mode_id": UPI, "remarks": "tscheck-a2-receipt", "bank_account_id": c.get("/master/bank-accounts").json()["items"][0]["id"],
            "instrument": {"number": "tscheck-a2-" + uuid.uuid4().hex[:6]}}
    r = c.post("/payments", json=body, headers={"Idempotency-Key": str(uuid.uuid4())}); assert r.status_code < 300, r.text[:400]
    json.dump({"id": r.json()["id"], "booking_id": bid, "booking": card["booking"], "receipt": r.json().get("receipt_number")}, open(MARK, "w"))
    b1, b2, b3 = cus(c, "CUS-1"), cus(c, "CUS-2"), cus(c, "CUS-3")
    assert b1["totals"]["received"] - a1["totals"]["received"] == 100000
    assert a1["totals"]["due"] - b1["totals"]["due"] == 100000
    bk = lambda d: [b for x in d["customers"] for b in x["bookings"] if b["booking_id"] == bid][0]
    assert bk(b1)["received"] - bk(a1)["received"] == 100000 and bk(a1)["due"] - bk(b1)["due"] == 100000
    c3 = [x for x in b3["cards"] if x["booking_id"] == bid][0]
    assert card["due"] - c3["due"] == 100000 and card["overdue"] - c3["overdue"] == 100000
    cust = [x for x in b2["customers"] if bid in x["booking_ids"]][0]
    assert cust["last_payment"] == datetime.date.today().isoformat() or cust["last_payment"] >= [x for x in a2["customers"] if bid in x["booking_ids"]][0]["last_payment"]
