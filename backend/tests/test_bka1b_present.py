"""Phase BKA1b (P07): Present mode + price preview. Route rules here; tools/lab/bka1b_lab.py proves the answers against
the website (Q-1454) and scans every flat's Present answers (Q-1455) on scratch copies."""

import asyncio

import pytest
import requests
from pydantic import ValidationError

from core.errors import ApiError
from routers import owner_app_present as PR
from tests.test_a3_status import API

ROUTES = [("GET", "/flats/f1/present"), ("POST", "/flats/f1/present/cost-sheet"), ("POST", "/flats/f1/price"),
          ("POST", "/bookings/breakdown-preview"), ("GET", "/flats/f1/plans")]  # fmt: skip


@pytest.mark.parametrize(("m", "path"), ROUTES)
def test_every_present_route_needs_a_linked_phone(m, path):
    r = requests.request(m, f"{API}/owner-app/v1/sales{path}", json={}, timeout=30)
    assert r.status_code == 401 and r.json()["code"] == "LINK_REVOKED"


@pytest.mark.parametrize("model", [PR.PresentOut, PR.CostSheetOut, PR.Media, PR.Line, PR.Plan, PR.FloorPlan])
def test_present_models_are_allow_lists(model):
    assert model.model_config["extra"] == "forbid"
    with pytest.raises(ValidationError):
        model.model_validate({"hold": {"for": "x"}, "booking_id": "b", "p5": 1})


def test_present_fields_are_the_d4_list_only():
    assert set(PR.PresentOut.model_fields) == {
        "flat_number", "floor", "floor_label", "tower", "flat_type", "area_sqft", "facing", "is_corner", "status",
        "list_price_paise", "photos", "media", "floor_plan"}  # fmt: skip
    assert set(PR.Media.model_fields) == {"hero_images", "video_urls", "virtual_tour_urls", "brochure_document_id",
                                          "map_embed_url"}  # fmt: skip


def test_present_is_always_a_display_status_viewer():
    wu = {"id": "u", "permissions": ["masters.project.view", "inventory.real_status.view", "x"]}
    assert PR.display_viewer(wu)["permissions"] == ["masters.project.view", "x"]
    assert "inventory.real_status.view" in wu["permissions"]  # the person's own rights are untouched


def _priced(monkeypatch, seen):
    async def fake(flat_id, body, wu):
        seen.append(body)
        return {"total_before_gst": 100, "p5": body.p5, "account": 100 - (body.p5 or 0), "total_p5": body.p5,
                "total_agreement_value": 105, "discount": {"amount": 0}}  # fmt: skip

    monkeypatch.setattr(PR.FC, "price_preview", fake)
    monkeypatch.setattr(PR, "need", lambda *a: None)


def test_price_for_a_person_without_p5_is_account_only(monkeypatch):
    seen = []
    _priced(monkeypatch, seen)
    acc = ({}, {"id": "u", "permissions": ["sales.booking.create"]})
    out = asyncio.run(PR.price("f1", PR.FC.PriceIn(), acc))
    assert seen[-1].p5 == 0 and not set(out) & set(PR.P5_KEYS) and out["account"] == 100
    for bad in (PR.FC.PriceIn(p5=10), PR.FC.PriceIn(p5=0, cash_in_agreement="include")):
        with pytest.raises(ApiError) as e:
            asyncio.run(PR.price("f1", bad, acc))
        assert e.value.status_code == 403
    p5 = ({}, {"id": "o", "permissions": ["sales.booking.create", "reports.cash_vs_account.view"]})
    out = asyncio.run(PR.price("f1", PR.FC.PriceIn(p5=10), p5))
    assert out["p5"] == 10 and seen[-1].p5 == 10  # the P5 person gets the website's answer as is


def test_the_routes_are_in_the_owner_app_openapi():
    spec = requests.get(f"{API}/openapi.json", timeout=60).json()["paths"]
    for m, p in ROUTES:
        p = p.replace("f1", "{flat_id}")
        assert spec[f"/api/owner-app/v1/sales{p}"][m.lower()]["tags"] == ["owner-app"]
