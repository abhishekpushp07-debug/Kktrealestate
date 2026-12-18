"""JRN-304: held until agreement at 70 % / 90 %; nothing held is billed. Plus demo BK-2627-3293 read-only."""
from conftest import login
from _h3a import booking, card, bills
def test_held_at_90_and_demo():
    c = login("admin@kkt.in")
    b = booking(c, "held", "3ADEMO90")
    A, P = b["account_agreed_paise"], b["cash_agreed_paise"]; D = A + P
    ds = [d for d in bills(c, b["id"])["demands"] if not d.get("voided")]
    assert all(d["total_demand_paise"] > 0 for d in ds)
    assert sum(d["account_demand_paise"] for d in ds) == round(A * 0.1)
    assert sum(d["cash_demand_paise"] for d in ds) == P  # P5 fully billed by 70 %
    cd = card(c, b["id"])
    assert cd["held_paise"] == round(D * 0.9) - P - round(A * 0.1) > 0, cd
    open("/tmp/tscheck_3a_held_bid", "w").write(b["id"])
    demo = next(r for r in c.get("/bookings/agreement-desk/list").json()["items"] if r["booking_number"] == "BK-2627-3293")
    assert demo["held_paise"] == 207505000 and demo["status"] == "Not ready"
    assert any("held until agreement" in a["text"] for a in demo["alerts"])
