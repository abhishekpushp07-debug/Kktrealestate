"""Phase BKA1b (P07): Present mode + price preview. Route rules here; tools/lab/bka1b_lab.py proves the answers against
the website (Q-1454) and scans every flat's Present answers (Q-1455) on scratch copies."""

import asyncio
import time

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


def test_present_media_cache_follows_the_data_stamp(monkeypatch):
    """bka1b: the per-project photos/CMS and per-block floor plans are shared ≤ 30 s behind the data stamp, so a photo
    or CMS edit (an audited write moves the stamp) shows on the next call, never after the TTL."""
    from services import ttlcache

    built, stamp = [], ["s1"]

    async def photos(pid, wu):
        built.append(("photos", pid))
        return {"photos": [{"url": f"/api/public/project-photo/{pid}/x?s=sig", "mime": "image/jpeg"}]}

    async def site(pid, wu):
        return {"website": {"hero_images": [f"h-{stamp[0]}"]}}

    async def blk(bid, wu):
        built.append(("block", bid))
        return {"floor_plans": [{"from_floor": 1, "to_floor": 2}]}

    async def ds():
        return stamp[0]

    monkeypatch.setattr(PR.PR, "list_photos", photos)
    monkeypatch.setattr(PR.CMS, "project_website", site)
    monkeypatch.setattr(PR, "get_block", blk)
    monkeypatch.setattr(ttlcache, "data_stamp", ds)
    wu = {"company_id": "c-test-bka1b", "permissions": []}
    pid = f"p-{time.time_ns()}"
    first = asyncio.run(PR.project_media(pid, wu))
    again = asyncio.run(PR.project_media(pid, wu))
    asyncio.run(PR.floor_plans("b1-" + pid, wu))
    asyncio.run(PR.floor_plans("b1-" + pid, wu))
    assert first == again and built.count(("photos", pid)) == 1 and built.count(("block", "b1-" + pid)) == 1
    stamp[0] = "s2"  # a CMS / photo edit anywhere moves the shared stamp
    fresh = asyncio.run(PR.project_media(pid, wu))
    assert fresh[1]["hero_images"] == ["h-s2"] and built.count(("photos", pid)) == 2
    assert PR.CACHE_S <= 30
