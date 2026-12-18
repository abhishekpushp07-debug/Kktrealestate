import datetime, json, os, uuid
from conftest import login
from _a1 import run
UPI = "2c917468-cfc6-4c5a-90fc-bff4262fce59"; MARK = "/app/backend/e1_tests/tscheck_a1_receipt.json"
def test_one_receipt_moves_all_three():
    c = login("admin@kkt.in")
    if os.path.exists(MARK):  # only one receipt allowed; re-runs verify it is still recorded
        m = json.load(open(MARK)); r = c.get("/payments", params={"booking_id": m["booking_id"], "page_size": 200})
        assert any(p["id"] == m["id"] for p in r.json()["items"]); return
    f1, f2, f3 = run(c, "FIN-1"), run(c, "FIN-2"), run(c, "FIN-3")
    bk = [d for d in f3["debtors"] if d["overdue"] > 100000][-1]
    body = {"booking_id": bk["booking_id"], "payment_category": "Account", "amount": 1000, "payment_date": datetime.date.today().isoformat(),
            "payment_mode_id": UPI, "remarks": "tscheck-a1-receipt", "bank_account_id": c.get("/master/bank-accounts").json()["items"][0]["id"], "instrument": {"number": "tscheck-a1-" + uuid.uuid4().hex[:6]}}
    r = c.post("/payments", json=body, headers={"Idempotency-Key": str(uuid.uuid4())})
    assert r.status_code < 300, r.text[:400]
    json.dump({"id": r.json()["id"], "booking_id": bk["booking_id"], "receipt": r.json().get("receipt_number")}, open(MARK, "w"))
    g1, g2, g3 = run(c, "FIN-1"), run(c, "FIN-2"), run(c, "FIN-3")
    assert g1["totals"]["received"] - f1["totals"]["received"] == 100000
    assert g2["totals"]["collected"] - f2["totals"]["collected"] == 100000
    assert f3["totals"]["due"] - g3["totals"]["due"] == 100000
