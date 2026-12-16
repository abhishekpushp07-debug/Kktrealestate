"""PRS1 (12.0.3, REQ-1710…1712): the Present cost sheet quotes a cost-ready flat with the wizard's 3j-v2 price at list
price (Account only, P5-free), and a legacy flat with the wizard's legacy breakdown. In-process, website handlers stubbed."""

import asyncio
import json

import pytest

from routers import owner_app_present as P

FLAT = {"id": "f1", "flat_number": "C-1402", "project_id": "p1", "block_id": "b1", "price_paise": 692380000}
PRICE = {"model": "3j-v2", "flat_after_discount": 6923800, "parking": {"value": 300000}, "maintenance": {"value": 217500},
         "others": [{"name": "Legal", "amount": 87500, "gst": {"percent": 0, "amount": 0}}], "total_before_gst": 7528800,
         "p5": 0, "account": 7528800, "total_p5": 0, "gst_account": {"percent": 5, "amount": 376440},
         "gst_parking": {"percent": None, "amount": 0}, "gst_maintenance": {"percent": None, "amount": 0},
         "total_gst": 376440, "total_agreement_value": 7905240, "total_deal_value": 7905240}  # fmt: skip


@pytest.fixture
def stubs(monkeypatch):
    seen = {}

    async def flat(fid, wu):
        return dict(seen["flat"])

    async def price_for(f, body):
        seen["p5"] = body.p5
        return PRICE

    async def breakdown(body, wu):
        seen["agreement_value"] = body.agreement_value
        return {"agreement_value_paise": 692380000, "agreement_gst_percent": 5, "agreement_gst_paise": 34619000,
                "charges": [{"name": "Club", "code": "CLUB", "base": None, "amount_paise": 10000000, "gst_percent": 18,
                             "gst_paise": 1800000, "total_paise": 11800000, "demand_at": "on_booking"}],
                "additional_charges_total_paise": 18700000, "gst_total_paise": 37985000, "total_final_value_paise": 749065000}  # fmt: skip

    async def plans(p, b):
        return [
            {
                "id": "pl1",
                "name": "Standard CLP",
                "is_default": True,
                "installments": [{"seq": 1, "name": "Booking", "percent": 10}],
            }
        ]

    monkeypatch.setattr(P, "web_user", lambda u: {"company_id": "c1", "permissions": ["sales.booking.create"]})
    monkeypatch.setattr(P, "need", lambda wu, *r: None)
    monkeypatch.setattr(P, "_flat", flat)
    monkeypatch.setattr(P.FC, "price_for", price_for)
    monkeypatch.setattr(P.BK, "breakdown_preview", breakdown)
    monkeypatch.setattr(P.CN, "applicable_plans", plans)
    return seen


def _sheet():
    return asyncio.run(P.cost_sheet("f1", P.CostSheetIn(), (None, {})))


def test_a_cost_ready_flat_is_the_wizards_price_at_list_price_account_only(stubs):
    stubs["flat"] = FLAT | {"cost_ready": True, "cost": {"flat": {}}}
    s = _sheet()
    assert (s["model"], s["total_before_gst_paise"], s["total_gst_paise"], s["total_deal_value_paise"]) == (
        "3j-v2",
        752880000,
        37644000,
        790524000,
    )
    assert (s["total_final_value_paise"], s["agreement_value_paise"], s["charges"], stubs["p5"]) == (
        790524000,
        752880000,
        [],
        0,
    )
    assert [p["name"] for p in s["parts"]] == ["Flat", "Parking", "Maintenance", "Legal"] and s["plan"][
        "name"
    ] == "Standard CLP"
    text = json.dumps(s).lower()
    assert not any(k in text for k in ('"p5', "cash", "total_p5", "agreement_base"))  # REQ-1711


def test_a_legacy_flat_is_the_wizards_legacy_breakdown_at_list_price(stubs):
    stubs["flat"] = FLAT | {"cost_ready": False}
    s = _sheet()
    assert (s["model"], s["total_final_value_paise"], stubs["agreement_value"]) == ("legacy", 749065000, 6923800.0)
    assert s["total_deal_value_paise"] is None and s["parts"] == [] and s["charges"][0]["name"] == "Club"


def test_a_flat_with_neither_cost_nor_price_is_409(stubs):
    stubs["flat"] = FLAT | {"cost_ready": False, "price_paise": None}
    with pytest.raises(P.ApiError) as e:
        _sheet()
    assert e.value.code == "COST_NOT_SET"
