"""12.1.2 TRF1 + AGR1 + AT3. Live proof: tools/lab/trf1_lab.py (website-only twins on 12.1.1 vs fix1212, lock mid-swap,
the actions answer of every booking), memory/qa/release12/release12_1_2.md."""

import inspect

from routers import bookings as BK
from services import booking_rules as RULES

PRICE = ("price", "price_paise", "price_breakup")


def test_flat_display_moves_only_the_display_fields():
    f = {"flat_number": "C-1202", "flat_type_code": "3BHK", "flat_type_id": "t", "saleable_sqft": 1400, "super_builtup_sqft": 1500,
         "floor": 12, "price_paise": 9, "price_breakup": [1]}  # fmt: skip
    got = BK._flat_display(f)
    assert got["flat_snapshot.flat_number"] == "C-1202" and got["flat_snapshot.floor"] == 12
    assert all(k.startswith("flat_snapshot.") for k in got)
    assert not any(k.split(".", 1)[1] in PRICE for k in got)  # the price stays as booked (discount back-fill reads it)


def test_transfer_and_swap_set_the_display_fields_in_their_own_update():
    tr = inspect.getsource(inspect.unwrap(BK.transfer_booking))
    sw = inspect.getsource(inspect.unwrap(BK.swap_bookings))
    assert "**_flat_display(nf)" in tr
    assert '"$set": {**sets_for(f, blocks[f["block_id"]]), **_flat_display(f)}' in sw  # both bookings, one unit


def test_agreement_signed_on_p5_first_gives_the_desk_reason():
    src = inspect.getsource(RULES.action_reasons)
    i = src.index('"agreement_signed": (')
    block = src[i : src.index('"correct_signed"', i)]
    assert "Agreement desk" in block and "BR.P5_FIRST" in block
    assert "Agreement desk" not in src[src.index('"correct_signed"') :]  # correct_signed unchanged
