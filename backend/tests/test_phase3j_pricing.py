"""Phase 3J v2 REQ-420 — the pricing table: the v2 money model to the rupee (≥ 30 cases, JRN-241/209/210/211/242)."""

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from services import price_model as PM  # noqa: E402
from utils import ApiError  # noqa: E402

# JRN-200 flat: 1,250 sq ft · ₹4,500/sq ft · parking ₹3,00,000 · maintenance ₹150/sq ft · club ₹50/sq ft · legal ₹25,000
OWNER = {
    "flat": {"mode": "per_sqft", "rate": 4500},
    "parking": {"mode": "fixed", "amount": 300000},
    "maintenance": {"mode": "per_sqft", "rate": 150},
    "others": [{"mode": "per_sqft", "rate": 50, "name": "Club"}, {"mode": "fixed", "amount": 25000, "name": "Legal"}],
}
D100 = {"discount_mode": "per_sqft", "discount_rate": 100}
ON = {"on": True}


def cost(flat, parking=None, maint=None, others=None):
    return {"flat": flat, "parking": parking, "maintenance": maint, "others": others or []}


R92 = cost(
    {"mode": "fixed", "amount": 8500000}, {"mode": "fixed", "amount": 500000}, {"mode": "fixed", "amount": 200000}
)
R92B = cost(
    {"mode": "fixed", "amount": 8500000},
    {"mode": "fixed", "amount": 400000},
    {"mode": "fixed", "amount": 200000},
    [{"mode": "fixed", "amount": 100000}],
)
FLAT1CR = cost({"mode": "fixed", "amount": 10000000})

CASES = [
    (
        "JRN-241 owner ₹92 L",
        R92,
        1000,
        {"p5": 5000000},
        {
            "total": 9200000,
            "account": 4200000,
            "gst_pct": 1,
            "gst": 42000,
            "agr": 4242000,
            "p5": 5000000,
            "deal": 9242000,
        },
    ),
    (
        "JRN-241 parking 4 L + other 1 L identical",
        R92B,
        1000,
        {"p5": 5000000},
        {"total": 9200000, "account": 4200000, "gst": 42000, "agr": 4242000, "deal": 9242000},
    ),
    (
        "JRN-209 discount + 1 %",
        OWNER,
        1250,
        {**D100, "p5": 1600000},
        {
            "discount": 125000,
            "fad": 5500000,
            "total": 6075000,
            "account": 4475000,
            "gst_pct": 1,
            "gst": 44750,
            "agr": 4519750,
            "p5": 1600000,
            "deal": 6119750,
            "total_gst": 44750,
        },
    ),
    (
        "JRN-210 P5 8 L → 5 %",
        OWNER,
        1250,
        {**D100, "p5": 800000},
        {"account": 5275000, "gst_pct": 5, "gst": 263750, "agr": 5538750, "deal": 6338750},
    ),
    (
        "JRN-211 account exactly 45,00,000 → 1 %",
        OWNER,
        1250,
        {**D100, "p5": 1575000},
        {"account": 4500000, "gst_pct": 1, "gst": 45000},
    ),
    (
        "JRN-211 account 45,00,001 → 5 %",
        OWNER,
        1250,
        {**D100, "p5": 1574999},
        {"account": 4500001, "gst_pct": 5, "gst": 225000},
    ),
    (
        "JRN-212 typing account fills P5",
        OWNER,
        1250,
        {**D100, "p5": 2075000, "account": 4000000},
        {"p5": 2075000, "account": 4000000},
    ),
    (
        "JRN-213 rate set by hand 5 % below threshold",
        OWNER,
        1250,
        {**D100, "p5": 1600000, "gst_account_percent": 5},
        {"gst_pct": 5, "gst_src": "set", "gst": 223750, "agr": 4698750},
    ),
    (
        "JRN-213 set by hand stays through split change",
        OWNER,
        1250,
        {**D100, "p5": 1000000, "gst_account_percent": 5},
        {"gst_pct": 5, "gst_src": "set", "account": 5075000},
    ),
    (
        "JRN-213 use auto → threshold rule",
        OWNER,
        1250,
        {**D100, "p5": 1600000, "gst_account_percent": None},
        {"gst_pct": 1, "gst_src": "auto"},
    ),
    (
        "JRN-242 maintenance GST on 18 %",
        OWNER,
        1250,
        {**D100, "p5": 1600000, "gst_maintenance": ON},
        {"g_maint": 33750, "agr": 4553500, "deal": 6153500, "gst_pct": 1},
    ),
    (
        "JRN-242 + parking GST on 18 %",
        OWNER,
        1250,
        {**D100, "p5": 1600000, "gst_maintenance": ON, "gst_parking": ON},
        {"g_maint": 33750, "g_park": 54000, "agr": 4607500, "deal": 6207500},
    ),
    (
        "JRN-242 maintenance 12 % set by hand",
        OWNER,
        1250,
        {**D100, "p5": 1600000, "gst_maintenance": {"on": True, "percent": 12}},
        {"g_maint": 22500, "g_maint_src": "set"},
    ),
    (
        "JRN-242 both off → back",
        OWNER,
        1250,
        {**D100, "p5": 1600000, "gst_maintenance": {"on": False}, "gst_parking": {"on": False}},
        {"agr": 4519750, "deal": 6119750, "total_gst": 44750},
    ),
    (
        "optional GST never moves the 1 %/5 % test",
        OWNER,
        1250,
        {**D100, "p5": 1575000, "gst_parking": ON, "gst_maintenance": ON},
        {"gst_pct": 1, "account": 4500000},
    ),
    (
        "other-cost GST switched on per line",
        OWNER,
        1250,
        {**D100, "p5": 1600000, "gst_others": [ON, None]},
        {"g_others": 11250, "agr": 4531000},
    ),
    (
        "other-cost GST second line at 5 %",
        OWNER,
        1250,
        {**D100, "p5": 1600000, "gst_others": [None, {"on": True, "percent": 5}]},
        {"g_others": 1250},
    ),
    (
        "Masters preset turns maintenance GST on",
        cost({"mode": "fixed", "amount": 4000000}, None, {"mode": "fixed", "amount": 200000, "gst_on": True}),
        1000,
        {"p5": 0},
        {"g_maint": 36000, "account": 4200000, "gst": 42000, "agr": 4278000},
    ),
    (
        "Masters preset 12 % on parking",
        cost(
            {"mode": "fixed", "amount": 4000000}, {"mode": "fixed", "amount": 300000, "gst_on": True, "gst_percent": 12}
        ),
        1000,
        {"p5": 0},
        {"g_park": 36000},
    ),
    (
        "booking switches a preset off",
        cost({"mode": "fixed", "amount": 4000000}, None, {"mode": "fixed", "amount": 200000, "gst_on": True}),
        1000,
        {"p5": 0, "gst_maintenance": {"on": False}},
        {"g_maint": 0},
    ),
    (
        "60 / 40 lakh → 1 %",
        FLAT1CR,
        1000,
        {"p5": 6000000},
        {"account": 4000000, "gst_pct": 1, "gst": 40000, "agr": 4040000, "deal": 10040000},
    ),
    (
        "50 / 50 lakh → 5 %",
        FLAT1CR,
        1000,
        {"p5": 5000000},
        {"account": 5000000, "gst_pct": 5, "gst": 250000, "agr": 5250000, "deal": 10250000},
    ),
    ("P5 ₹0 allowed", OWNER, 1250, {**D100, "p5": 0}, {"p5": 0, "account": 6075000, "gst_pct": 5, "gst": 303750}),
    (
        "GST on account set to 0 %",
        FLAT1CR,
        1000,
        {"p5": 0, "gst_account_percent": 0},
        {"gst": 0, "agr": 10000000, "deal": 10000000},
    ),
    (
        "discount as ₹ total",
        OWNER,
        1250,
        {"discount_mode": "total", "discount_total": 125000, "p5": 1600000},
        {"discount": 125000, "total": 6075000},
    ),
    ("no discount", OWNER, 1250, {"p5": 1600000}, {"discount": 0, "total": 6200000, "account": 4600000, "gst_pct": 5}),
    (
        "fractional discount rate rounds half up",
        OWNER,
        1250,
        {"discount_mode": "per_sqft", "discount_rate": 33.33, "p5": 0},
        {"discount": 41663},
    ),
    (
        "0 parking",
        cost({"mode": "per_sqft", "rate": 4000}),
        1000,
        {"p5": 1000000},
        {"parking": 0, "total": 4000000, "account": 3000000, "gst": 30000},
    ),
    (
        "parking per sq ft ₹200",
        cost({"mode": "per_sqft", "rate": 4500}, {"mode": "per_sqft", "rate": 200}),
        1250,
        {"p5": 0},
        {"parking": 250000, "total": 5875000},
    ),
    (
        "2 parking on one fixed line",
        cost({"mode": "per_sqft", "rate": 4500}, {"mode": "fixed", "amount": 600000}),
        1250,
        {"p5": 2000000},
        {"parking": 600000, "total": 6225000, "account": 4225000, "gst_pct": 1},
    ),
    (
        "maintenance per sq ft ₹240 inside the split",
        cost({"mode": "fixed", "amount": 5000000}, None, {"mode": "per_sqft", "rate": 240}),
        1250,
        {"p5": 1000000},
        {"maint": 300000, "total": 5300000, "account": 4300000, "gst": 43000},
    ),
    ("per sq ft rounding half up", cost({"mode": "per_sqft", "rate": 4500.5}), 1001, {"p5": 0}, {"flat": 4505001}),
    ("fractional area", cost({"mode": "per_sqft", "rate": 4000}), 1234.56, {"p5": 0}, {"flat": 4938240}),
    (
        "project rounding nearest 1000",
        cost({"mode": "per_sqft", "rate": 4567}),
        1111,
        {"p5": 0, "_rounding": "nearest_1000"},
        {"flat": 5074000},
    ),
    ("GST rounding to the rupee", cost({"mode": "fixed", "amount": 3000050}), 1000, {"p5": 0}, {"gst": 30001}),
    (
        "discount = flat value, parking remains",
        cost({"mode": "fixed", "amount": 100000}, {"mode": "fixed", "amount": 50000}),
        100,
        {"discount_total": 100000, "p5": 0},
        {"fad": 0, "total": 50000, "account": 50000, "gst": 500},
    ),
]

PICK = {
    "flat": lambda p: p["flat"]["value"],
    "discount": lambda p: p["discount"]["amount"],
    "fad": lambda p: p["flat_after_discount"],
    "parking": lambda p: p["parking"]["value"],
    "maint": lambda p: p["maintenance"]["value"],
    "total": lambda p: p["total_before_gst"],
    "p5": lambda p: p["p5"],
    "account": lambda p: p["account"],
    "gst_pct": lambda p: p["gst_account"]["percent"],
    "gst_src": lambda p: p["gst_account"]["source"],
    "gst": lambda p: p["gst_account"]["amount"],
    "g_park": lambda p: p["gst_parking"]["amount"],
    "g_maint": lambda p: p["gst_maintenance"]["amount"],
    "g_maint_src": lambda p: p["gst_maintenance"]["source"],
    "g_others": lambda p: sum(o["gst"]["amount"] for o in p["others"]),
    "total_gst": lambda p: p["total_gst"],
    "agr": lambda p: p["total_agreement_value"],
    "deal": lambda p: p["total_deal_value"],
}


def test_table_has_at_least_30_cases():
    assert len(CASES) >= 30


@pytest.mark.parametrize("name,c,area,inp,exp", CASES, ids=[c[0] for c in CASES])
def test_pricing_case(name, c, area, inp, exp):
    inp = dict(inp)
    rounding = inp.pop("_rounding", None)
    p = PM.compute(c, area, inp, rounding)
    assert {k: PICK[k](p) for k in exp} == exp
    # Q-60 tie-out laws
    assert (
        p["total_before_gst"]
        == p["flat_after_discount"] + p["parking"]["value"] + p["maintenance"]["value"] + p["others_total"]
    )
    assert p["total_before_gst"] == p["p5"] + p["account"]
    assert p["total_agreement_value"] == p["account"] + p["total_gst"]
    assert p["total_deal_value"] == p["total_p5"] + p["total_agreement_value"]
    assert p["total_gst"] == p["gst_account"]["amount"] + p["gst_parking"]["amount"] + p["gst_maintenance"][
        "amount"
    ] + sum(o["gst"]["amount"] for o in p["others"])


@pytest.mark.parametrize(
    "inp,code",
    [
        ({}, "P5_MISSING"),
        ({"p5": 6075000}, "ACCOUNT_ZERO"),
        ({"p5": 6075001}, "SPLIT_MISMATCH"),
        ({"p5": 1600000, "account": 1}, "SPLIT_MISMATCH"),
        ({"p5": 1600000, "gst_account_percent": 29}, "VALIDATION_ERROR"),
        ({"p5": 1600000, "gst_parking": {"on": True, "percent": 30}}, "VALIDATION_ERROR"),
    ],
)
def test_pricing_refusals(inp, code):
    with pytest.raises(ApiError) as e:
        PM.compute(OWNER, 1250, {**D100, **inp})
    assert e.value.code == code


def test_discount_above_flat_value_refused():
    with pytest.raises(ApiError) as e:
        PM.compute(OWNER, 1250, {"discount_mode": "total", "discount_total": 5625001, "p5": 0})
    assert e.value.code == "DISCOUNT_TOO_HIGH"


def test_per_sqft_needs_area_and_ready():
    with pytest.raises(ApiError) as e:
        PM.cost_totals(OWNER, 0)
    assert e.value.code == "AREA_MISSING"
    assert not PM.is_ready(0, OWNER) and PM.is_ready(1250, OWNER)


def test_locked_lines_must_match():
    p = PM.compute(OWNER, 1250, {"p5": 1600000})
    PM.check_locked(p, {"flat_value": 5625000, "parking": 300000, "maintenance": 187500, "others_total": 87500})
    with pytest.raises(ApiError) as e:
        PM.check_locked(p, {"maintenance": 1})
    assert e.value.code == "PRICE_CHANGED"


def test_three_totals_new_and_old_model():
    p = PM.compute(OWNER, 1250, {**D100, "p5": 1600000})
    new = PM.three_totals({"pricing": {"model": "3j-v2", "price": p}})
    assert new == {
        "total_deal_value_paise": 611975000,
        "total_agreement_value_paise": 451975000,
        "total_p5_paise": 160000000,
        "price_model": "new",
    }
    old = PM.three_totals(
        {
            "cash_agreed_paise": 100,
            "account_agreed_paise": 900,
            "agreement_value_paise": 1000,
            "other_charges": [{"code": "AGR_GST", "total_paise": 9}, {"code": "MAINT", "total_paise": 50}],
            "pricing": {"total_final_value_paise": 1059},
        }
    )
    assert old == {
        "total_deal_value_paise": 1059,
        "total_agreement_value_paise": 909,
        "total_p5_paise": 100,
        "price_model": "old",
    }
