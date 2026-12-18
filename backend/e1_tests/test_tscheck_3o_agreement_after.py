"""JRN-361: after paying P5 ₹60 L + bills, Agreement done saves, no catch-up, alert clears; 100 % bills Account ₹20 L + GST, no remark."""
from _h3o_scn import scenario, L


def test_agreement_after_overflow():
    s = scenario()
    assert s["card_B_paid"]["p5_left_paise"] == 0 and s["card_B_paid"]["status"] == "Ready for agreement"
    assert s["agr_preview"]["catch_up_account_paise"] == 0 and s["agr_preview"]["catch_up_cash_paise"] == 0, s["agr_preview"]
    assert s["agr_status"] == 200 and s["agr_resp"].get("bills") == [], s["agr_resp"]
    assert s["snap"]["B_after_agr"] == s["snap"]["B80"]  # no new bill
    assert s["card_B_before"]["account_billed_above_cap"] and not s["card_B_after"]["account_billed_above_cap"]
    b100 = s["snap"]["B_final"][6]
    assert (b100["p5"], b100["acc"], b100["gst"], b100["remark"]) == (0, 20 * L, 20_000_00, None), b100
