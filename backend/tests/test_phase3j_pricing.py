"""Phase 3J-E REQ-420 — the pricing table: the money model to the rupee (≥ 30 cases)."""

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from services import price_model as PM  # noqa: E402
from utils import ApiError  # noqa: E402

OWNER = {
    "flat": {"mode": "per_sqft", "rate": 4500},
    "parking": {"mode": "fixed", "amount": 300000},
    "maintenance": {"mode": "per_sqft", "rate": 150},
    "others": [{"mode": "per_sqft", "rate": 50, "name": "Club"}, {"mode": "fixed", "amount": 25000, "name": "Legal"}],
}


def cost(flat=None, parking=None, maint=None, others=None):
    return {
        "flat": flat or {"mode": "fixed", "amount": 0},
        "parking": parking,
        "maintenance": maint,
        "others": others or [],
    }


# (case, cost, area, inputs, expected subset)
CASES = [
    (
        "owner mockup 1 %",
        OWNER,
        1250,
        {"discount_mode": "per_sqft", "discount_rate": 100, "cash": 1400000},
        {
            "flat_value": 5625000,
            "discount": 125000,
            "fad": 5500000,
            "fp": 5800000,
            "account": 4400000,
            "gst_pct": 1,
            "gst": 44000,
            "agreement": 4444000,
            "package": 5844000,
            "maint": 187500,
            "maint_gst": 33750,
            "others": 87500,
            "others_gst": 15750,
            "final": 6168500,
        },
    ),
    (
        "owner mockup → 5 % (cash 8 lakh)",
        OWNER,
        1250,
        {"discount_mode": "per_sqft", "discount_rate": 100, "cash": 800000},
        {
            "account": 5000000,
            "gst_pct": 5,
            "gst": 250000,
            "agreement": 5250000,
            "package": 6050000,
            "final": 6050000 + 187500 + 33750 + 87500 + 15750,
        },
    ),
    (
        "account exactly 45,00,000 → 1 %",
        OWNER,
        1250,
        {"discount_mode": "per_sqft", "discount_rate": 100, "cash": 1300000},
        {"account": 4500000, "gst_pct": 1, "gst": 45000},
    ),
    (
        "account 45,00,001 → 5 %",
        OWNER,
        1250,
        {"discount_mode": "per_sqft", "discount_rate": 100, "cash": 1299999},
        {"account": 4500001, "gst_pct": 5, "gst": 225000},
    ),
    (
        "60 / 40 lakh → 1 %",
        cost({"mode": "fixed", "amount": 10000000}),
        1000,
        {"cash": 6000000},
        {"account": 4000000, "gst_pct": 1, "gst": 40000, "agreement": 4040000, "package": 10040000, "final": 10040000},
    ),
    (
        "50 / 50 lakh → 5 %",
        cost({"mode": "fixed", "amount": 10000000}),
        1000,
        {"cash": 5000000},
        {"account": 5000000, "gst_pct": 5, "gst": 250000, "agreement": 5250000, "package": 10250000},
    ),
    (
        "typing account fills cash",
        OWNER,
        1250,
        {"discount_mode": "per_sqft", "discount_rate": 100, "cash": 1800000, "account": 4000000},
        {"cash": 1800000, "account": 4000000, "gst_pct": 1},
    ),
    (
        "GST set by hand 5 % below threshold",
        OWNER,
        1250,
        {"discount_mode": "per_sqft", "discount_rate": 100, "cash": 1400000, "gst_account_percent": 5},
        {"gst_pct": 5, "gst_src": "set", "gst": 220000, "agreement": 4620000},
    ),
    (
        "GST set by hand 0 %",
        OWNER,
        1250,
        {"discount_mode": "per_sqft", "discount_rate": 100, "cash": 1400000, "gst_account_percent": 0},
        {"gst_pct": 0, "gst": 0, "agreement": 4400000},
    ),
    (
        "GST set by hand 1 % above threshold",
        OWNER,
        1250,
        {"discount_mode": "per_sqft", "discount_rate": 100, "cash": 800000, "gst_account_percent": 1},
        {"gst_pct": 1, "gst": 50000},
    ),
    (
        "maintenance GST set by hand 12 %",
        OWNER,
        1250,
        {"discount_mode": "per_sqft", "discount_rate": 100, "cash": 1400000, "maint_gst_percent": 12},
        {"maint_gst": 22500},
    ),
    (
        "other-cost GST by hand per line",
        OWNER,
        1250,
        {"discount_mode": "per_sqft", "discount_rate": 100, "cash": 1400000, "others_gst_percent": [0, 18]},
        {"others_gst": 4500},
    ),
    (
        "discount as total",
        OWNER,
        1250,
        {"discount_mode": "total", "discount_total": 125000, "cash": 1400000},
        {"discount": 125000, "fad": 5500000},
    ),
    (
        "no discount",
        OWNER,
        1250,
        {"cash": 1400000},
        {"discount": 0, "fad": 5625000, "fp": 5925000, "account": 4525000, "gst_pct": 5},
    ),
    (
        "discount per sq ft fractional rate",
        OWNER,
        1250,
        {"discount_mode": "per_sqft", "discount_rate": 33.33, "cash": 0},
        {"discount": 41663},
    ),
    (
        "cash 0 allowed",
        OWNER,
        1250,
        {"discount_mode": "per_sqft", "discount_rate": 100, "cash": 0},
        {"cash": 0, "account": 5800000, "gst_pct": 5},
    ),
    (
        "0 parking",
        cost({"mode": "per_sqft", "rate": 4000}, None),
        1000,
        {"cash": 1000000},
        {"parking": 0, "fp": 4000000, "account": 3000000, "gst": 30000},
    ),
    (
        "parking per sq ft ₹200",
        cost({"mode": "per_sqft", "rate": 4500}, {"mode": "per_sqft", "rate": 200}),
        1250,
        {"cash": 0},
        {"parking": 250000, "fp": 5875000},
    ),
    (
        "parking fixed (2 slots on one line)",
        cost({"mode": "per_sqft", "rate": 4500}, {"mode": "fixed", "amount": 600000}),
        1250,
        {"cash": 2000000},
        {"parking": 600000, "fp": 6225000, "account": 4225000, "gst_pct": 1},
    ),
    (
        "flat fixed amount",
        cost({"mode": "fixed", "amount": 4321987}),
        900,
        {"cash": 21987},
        {"flat_value": 4321987, "account": 4300000, "gst": 43000},
    ),
    (
        "maintenance fixed ₹3,00,000",
        cost({"mode": "fixed", "amount": 5000000}, None, {"mode": "fixed", "amount": 300000}),
        1250,
        {"cash": 1000000},
        {"maint": 300000, "maint_gst": 54000},
    ),
    (
        "maintenance per sq ft ₹240",
        cost({"mode": "fixed", "amount": 5000000}, None, {"mode": "per_sqft", "rate": 240}),
        1250,
        {"cash": 1000000},
        {"maint": 300000, "maint_gst": 54000},
    ),
    (
        "other per sq ft ₹50",
        cost({"mode": "fixed", "amount": 5000000}, None, None, [{"mode": "per_sqft", "rate": 50}]),
        1250,
        {"cash": 1000000},
        {"others": 62500, "others_gst": 11250},
    ),
    (
        "other fixed ₹25,000",
        cost({"mode": "fixed", "amount": 5000000}, None, None, [{"mode": "fixed", "amount": 25000}]),
        1250,
        {"cash": 1000000},
        {"others": 25000, "others_gst": 4500},
    ),
    (
        "per sq ft rounding half up (rate × area .5)",
        cost({"mode": "per_sqft", "rate": 4500.5}),
        1001,
        {"cash": 0},
        {"flat_value": 4505001},
    ),
    ("fractional area", cost({"mode": "per_sqft", "rate": 4000}), 1234.56, {"cash": 0}, {"flat_value": 4938240}),
    (
        "rounding nearest_1000",
        cost({"mode": "per_sqft", "rate": 4567}),
        1111,
        {"cash": 0, "_rounding": "nearest_1000"},
        {"flat_value": 5074000},
    ),
    (
        "rounding nearest_100",
        cost({"mode": "per_sqft", "rate": 4567}),
        1111,
        {"cash": 0, "_rounding": "nearest_100"},
        {"flat_value": 5073900},
    ),
    (
        "GST rounding on account (₹50 paise up)",
        cost({"mode": "fixed", "amount": 3000050}),
        1000,
        {"cash": 0},
        {"gst": 30001},
    ),
    (
        "account just below threshold with GST",
        cost({"mode": "fixed", "amount": 4499999}),
        1000,
        {"cash": 0},
        {"gst_pct": 1, "gst": 45000},
    ),
    (
        "discount equal to flat value with parking",
        cost({"mode": "fixed", "amount": 100000}, {"mode": "fixed", "amount": 50000}),
        100,
        {"discount_total": 100000, "cash": 0},
        {"fad": 0, "fp": 50000, "account": 50000, "gst": 500},
    ),
    (
        "final = package + charges + GST, everything on",
        OWNER,
        1250,
        {
            "discount_mode": "total",
            "discount_total": 25000,
            "cash": 2000000,
            "gst_account_percent": 5,
            "maint_gst_percent": 18,
            "others_gst_percent": [18, 18],
        },
        {
            "fp": 5900000,
            "account": 3900000,
            "gst": 195000,
            "agreement": 4095000,
            "package": 6095000,
            "final": 6095000 + 187500 + 33750 + 87500 + 15750,
        },
    ),
]

PICK = {
    "flat_value": lambda p: p["flat"]["value"],
    "discount": lambda p: p["discount"]["amount"],
    "fad": lambda p: p["flat_after_discount"],
    "parking": lambda p: p["parking"]["value"],
    "fp": lambda p: p["flat_plus_parking"],
    "cash": lambda p: p["cash"],
    "account": lambda p: p["account"],
    "gst_pct": lambda p: p["gst_account"]["percent"],
    "gst_src": lambda p: p["gst_account"]["source"],
    "gst": lambda p: p["gst_account"]["amount"],
    "agreement": lambda p: p["agreement_value"],
    "package": lambda p: p["package"],
    "maint": lambda p: p["maintenance"]["value"],
    "maint_gst": lambda p: p["maintenance_gst"]["amount"],
    "others": lambda p: p["others_total"],
    "others_gst": lambda p: p["others_gst"],
    "final": lambda p: p["final"],
}


def test_table_has_at_least_30_cases():
    assert len(CASES) >= 30


@pytest.mark.parametrize("name,c,area,inp,exp", CASES, ids=[c[0] for c in CASES])
def test_pricing_case(name, c, area, inp, exp):
    inp = dict(inp)
    rounding = inp.pop("_rounding", None)
    p = PM.compute(c, area, inp, rounding)
    got = {k: PICK[k](p) for k in exp}
    assert got == exp
    # the four tie-out laws hold on every case
    assert p["flat_plus_parking"] == p["cash"] + p["account"]
    assert p["agreement_value"] == p["account"] + p["gst_account"]["amount"]
    assert p["package"] == p["agreement_value"] + p["cash"]
    assert (
        p["final"]
        == p["package"]
        + p["maintenance"]["value"]
        + p["maintenance_gst"]["amount"]
        + p["others_total"]
        + p["others_gst"]
    )


@pytest.mark.parametrize(
    "inp,code",
    [
        ({}, "CASH_MISSING"),
        ({"cash": 5800000}, "ACCOUNT_ZERO"),
        ({"cash": 5800001}, "SPLIT_MISMATCH"),
        ({"cash": 1400000, "account": 1}, "SPLIT_MISMATCH"),
        ({"discount_total": 5625001, "cash": 0}, "DISCOUNT_TOO_HIGH"),
        ({"cash": 1400000, "gst_account_percent": 29}, "VALIDATION_ERROR"),
    ],
)
def test_pricing_refusals(inp, code):
    with pytest.raises(ApiError) as e:
        PM.compute(
            OWNER,
            1250,
            {"discount_mode": "per_sqft", "discount_rate": 100, **inp} if "discount_total" not in inp else inp,
        )
    assert e.value.code == code


def test_per_sqft_needs_area():
    with pytest.raises(ApiError) as e:
        PM.cost_totals(OWNER, 0)
    assert e.value.code == "AREA_MISSING"
    assert not PM.is_ready(0, OWNER) and PM.is_ready(1250, OWNER)


def test_locked_lines_must_match():
    p = PM.compute(OWNER, 1250, {"cash": 1400000})
    PM.check_locked(p, {"flat_value": 5625000, "parking": 300000, "maintenance": 187500, "others_total": 87500})
    with pytest.raises(ApiError) as e:
        PM.check_locked(p, {"flat_value": 5000000})
    assert e.value.code == "PRICE_CHANGED"
