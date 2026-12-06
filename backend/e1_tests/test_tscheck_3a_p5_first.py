"""JRN-303: P5-first at booking (10 %) and at 50 %; no ₹0 bill; three totals consistent."""
from conftest import login
from _h3a import booking, card, bills, TODAY
def test_p5_first_booking_and_50():
    c = login("admin@kkt.in")
    b = booking(c, "p5first", "3ADEMO50")
    A, P = b["account_agreed_paise"], b["cash_agreed_paise"]; D = A + P
    assert b["billing_rule"] == "p5_first"
    bb = bills(c, b["id"]); ds = sorted([d for d in bb["demands"] if not d.get("voided")], key=lambda d: d["installment_seq"])
    assert all(d["total_demand_paise"] > 0 for d in ds), "₹0 bill present"
    first = ds[0]
    assert first["cumulative_percent"] == 10 and first["account_demand_paise"] == round(A * 0.1) and first["cash_demand_paise"] == round(P * 0.1)
    gst = next(o for o in bb["other_charges"] if o["code"] == "AGR_GST")
    assert gst["demanded_paise"] == round(gst["total_paise"] * first["account_demand_paise"] / A)
    cd = card(c, b["id"])
    assert cd["account_billed_paise"] == round(A * 0.1) and cd["held_paise"] == 0
    assert cd["p5_billed_paise"] == round(D * 0.5) - round(A * 0.1)
    t = bb["three_totals"]
    assert t["total_agreement_value_paise"] == A + gst["total_paise"] and t["total_p5_paise"] == P
    assert t["total_deal_value_paise"] == t["total_agreement_value_paise"] + t["total_p5_paise"]
