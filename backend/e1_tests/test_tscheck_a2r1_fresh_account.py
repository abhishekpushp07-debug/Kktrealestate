import datetime, json, os, uuid
from _a2 import login, cus, fin
UPI = "2c917468-cfc6-4c5a-90fc-bff4262fce59"; MARK = "/app/backend/e1_tests/tscheck_a2r1_receipt.json"
SKIP = {"BK-2627-3247", "BK-2526-3881"}
def bk(d, bid): return [b for x in d["customers"] for b in x["bookings"] if b["booking_id"] == bid][0]
def test_account_due_receipt_moves_cus1_cus3_fin1():
    c = login("admin@kkt.in")
    if os.path.exists(MARK):
        m = json.load(open(MARK)); r = c.get("/payments", params={"booking_id": m["booking_id"], "page_size": 200})
        assert any(p["id"] == m["id"] for p in r.json()["items"]); return
    a1, a3, f1 = cus(c, "CUS-1"), cus(c, "CUS-3"), fin(c, "FIN-1")
    cards = {x["booking_id"]: x for x in a3["cards"]}
    cand = [b for x in a1["customers"] for b in x["bookings"] if b["account_due"] > 500000 and b["booking"] not in SKIP and b["booking_id"] in cards and cards[b["booking_id"]]["overdue"] > 500000]
    b0 = cand[-1]; bid = b0["booking_id"]
    body = {"booking_id": bid, "payment_category": "Account", "amount": 1000, "payment_date": datetime.date.today().isoformat(),
            "payment_mode_id": UPI, "remarks": "tscheck-a2r1-receipt", "bank_account_id": c.get("/master/bank-accounts").json()["items"][0]["id"],
            "instrument": {"number": "tscheck-a2r1-" + uuid.uuid4().hex[:6]}}
    r = c.post("/payments", json=body, headers={"Idempotency-Key": str(uuid.uuid4())}); assert r.status_code < 300, r.text[:400]
    json.dump({"id": r.json()["id"], "booking_id": bid, "booking": b0["booking"], "receipt": r.json().get("receipt_number")}, open(MARK, "w"))
    b1, b3, g1 = cus(c, "CUS-1"), cus(c, "CUS-3"), fin(c, "FIN-1")
    n = bk(b1, bid)
    assert b0["due"] - n["due"] == 100000 and b0["account_due"] - n["account_due"] == 100000, (b0["booking"], b0["due"], n["due"], b0["account_due"], n["account_due"])
    c3 = [x for x in b3["cards"] if x["booking_id"] == bid][0]; c0 = cards[bid]
    assert c0["due"] - c3["due"] == 100000 and c0["overdue"] - c3["overdue"] == 100000, (c0["due"], c3["due"], c0["overdue"], c3["overdue"])
    assert f1["totals"]["due"] - g1["totals"]["due"] == 100000, (f1["totals"]["due"], g1["totals"]["due"])
    print("booking", b0["booking"], "receipt", r.json().get("receipt_number"))
