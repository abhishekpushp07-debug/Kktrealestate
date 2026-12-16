"""JRN-582: Cash band green → amber → red; warns, never blocks; 'Cash limit crossed' history row."""
import sys
from datetime import date
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _mc4 import company, setup, book, items  # noqa: E402


def test_band_tones_red_line_and_history():
    c, a = company()
    plan, proj, custs = setup(a, c["cid"])
    b = book(a, plan, proj, custs[4], choice="ignore")
    cash = {m["code"]: m for m in items(a.call("GET", "/master/payment-modes"))}["CASH"]["id"]

    def pay(amt):
        p = a.call("POST", "/payments", {"booking_id": b["id"], "amount": amt, "payment_date": str(date.today()),
                                         "payment_mode_id": cash, "payment_category": "Cash"})
        assert p, f"cash receipt {amt} refused"
        return a.call("GET", f"/bookings/{b['id']}/cash-band")

    assert pay(100000)["tone"] == "green"
    assert pay(60000)["tone"] == "amber"
    r = pay(50000)
    assert r["tone"] == "red" and r["cash_paise"] == 21000000, r
    assert "s.185" in r["note"] and "₹20,000" in r["note"]
    h = a.call("GET", "/history/record", entity_type="booking", entity_id=b["id"])
    rows = [x for x in h["items"] if x["action"] == "Cash limit crossed"]
    assert rows, [x["action"] for x in h["items"]]
