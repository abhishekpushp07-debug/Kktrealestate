"""Money correctness: 3 seeded bookings show identical figures on booking card, Customer 360, Outstanding,
Customer status and Cash vs Account, in whole rupees. Read-only."""
import pytest
from _h3i import find_booking, surfaces

CASES = [("Ramesh Jha", "C-404"), ("Sanjay Jha", "A-301"), ("Meera Thakur", "B-203")]


@pytest.mark.parametrize("name,flat", CASES)
def test_surfaces_agree(api, name, flat):
    b = find_booking(api, name, flat)
    s = surfaces(api, b)
    o, cs, cva, card, c3 = s["outstanding"], s["customer_status"], s["cash_vs_account"], s["card"], s["c360"]
    # all-in (instalments + other charges)
    assert (card["billed_paise"], card["received_paise"], card["balance"]["due_paise"]) == \
           (o["udhar_paise"], o["jama_paise"], o["outstanding_paise"])
    assert c3["due_paise"] == o["outstanding_paise"]
    # instalment basis: Customer status == Cash vs Account
    assert cs["bills_raised"] == cva["cash_raised_paise"] + cva["account_raised_paise"]
    assert cs["cash_received"] == cva["cash_received_paise"] and cs["account_received"] == cva["account_received_paise"]
    for v in [o["udhar_paise"], o["jama_paise"], o["outstanding_paise"], cs["bills_raised"]]:
        assert v % 100 == 0, f"not whole rupees: {v}"
