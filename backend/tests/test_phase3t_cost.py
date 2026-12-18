"""3T decisions 1–3: type defaults create the 3J flat-cost record (flat line only) for unbooked flats without one;
a Fixed-amount type prices the flat as a fixed line; the record's total is exactly the flat's price_paise."""

from services import price_model as PM
from services.pricing import default_fields

BLOCK = {"id": "b", "floor_start": 1, "floor_rise_per_sqft": 50}
RATE_FT = {"default_saleable_sqft": 1234.56, "base_rate_per_sqft": 4567.89}
FIXED_FT = {"default_saleable_sqft": 1650, "base_price": 8200000}


def _check(ch, rounding):
    t = PM.cost_totals(ch["cost"], ch["saleable_sqft"], rounding)
    assert ch["price_paise"] == t["flat"] * 100  # the cost record equals the price_paise path, same rounding
    assert ch["cost_ready"] and ch["pricing_status"] == "ready"
    assert ch["cost"]["parking"] is None and ch["cost"]["maintenance"] is None and ch["cost"]["others"] == []
    return t["flat"]


def test_rate_type_creates_per_sqft_flat_line():
    for rounding in ("none", "nearest_100", "nearest_1000"):
        setup = {"rounding": rounding, "floor_rise_enabled": False}
        ch = default_fields({"floor": 3}, RATE_FT, BLOCK, setup, "u")
        assert ch["cost"]["flat"] == {"mode": "per_sqft", "rate": 4567.89, "amount": None}
        flat = _check(ch, rounding)
        assert flat == PM.round_rule(5639334, rounding)


def test_floor_rise_goes_into_the_rate():
    setup = {"rounding": "none", "floor_rise_enabled": True}
    ch = default_fields({"floor": 3}, {"default_saleable_sqft": 1000, "base_rate_per_sqft": 4500}, BLOCK, setup, "u")
    assert ch["cost"]["flat"]["rate"] == 4600
    assert _check(ch, "none") == 4600000


def test_fixed_type_is_a_fixed_line():
    ch = default_fields({"floor": 1}, FIXED_FT, BLOCK, {"rounding": "nearest_1000"}, "u")
    assert ch["cost"]["flat"] == {"mode": "fixed", "rate": None, "amount": 8200000}
    assert ch["pricing_mode"] == "lump_sum"
    assert _check(ch, "nearest_1000") == 8200000


def test_existing_cost_record_is_never_overwritten():
    assert default_fields({"cost": {"flat": {"mode": "fixed", "amount": 1}}}, RATE_FT, BLOCK, {}, "u") == {}


def test_no_area_means_no_cost_record():
    ch = default_fields({}, {"base_rate_per_sqft": 4500}, BLOCK, {"rounding": "none"}, "u")
    assert "cost" not in ch
