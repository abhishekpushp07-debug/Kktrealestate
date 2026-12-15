"""Phase BKA1a (P06): the owner app's inventory read. Route-level rules here; the lab (tools/lab/bka1a_lab.py) proves
the answers equal the website's for each person (Q-1454) on scratch copies."""

import orjson
import pytest
import requests

from core.errors import ApiError
from routers import owner_app_sales as SA
from tests.test_a3_status import API

ROUTES = ["/projects", "/projects/p1/towers", "/towers/b1/grid", "/flats/f1/card"]


@pytest.mark.parametrize("path", ROUTES)
def test_every_sales_route_needs_a_linked_phone(path):
    r = requests.get(f"{API}/owner-app/v1/sales{path}", timeout=30)
    assert r.status_code == 401 and r.json()["code"] == "LINK_REVOKED"
    r = requests.get(f"{API}/owner-app/v1/sales{path}", headers={"Authorization": "Bearer nope"}, timeout=30)
    assert r.status_code == 401


def test_a_missing_right_is_the_websites_own_403():
    from deps import require_any

    with pytest.raises(ApiError) as app:
        SA.need({"permissions": ["reports.x.view"]}, "masters.project.view")
    dep = require_any("masters.project.view")

    class Req:
        class state:
            pass

    import asyncio

    with pytest.raises(ApiError) as web:
        asyncio.run(dep(Req(), {"permissions": ["reports.x.view"]}))
    a, w = app.value, web.value
    assert (a.status_code, a.detail, a.code, a.extra) == (w.status_code, w.detail, w.code, w.extra)
    SA.need({"permissions": ["masters.project.view"]}, "masters.project.view")


def test_list_params_are_plain_values_like_fastapi_builds_them():
    p = SA.list_params(2, 50)
    assert (p.page, p.page_size, p.search, p.sort, p.include_inactive, p.cursor, p.limit, p.format) == (
        2, 50, None, "name", False, None, None, None)  # fmt: skip
    assert (p.with_total, p.fields, p.include, p.exact) == (None, None, None, False)
    assert p.sort_spec(["name"]) == [("name", 1), ("id", 1)]


def _grid(floors: int, per: int) -> dict:
    flat = {"id": "x" * 36, "flat_number": "A-1001", "status": "Available", "price_paise": 123456789, "pad": "y" * 300}
    return {"block": {"id": "b"}, "positions": list(range(1, per + 1)), "counts": {"total": floors * per},
            "floors": [{"floor": f, "label": str(f), "kind": "units", "flats": [flat] * per} for f in range(floors, 0, -1)]}  # fmt: skip


def test_grid_floors_come_in_pages_under_60kb_and_join_back_to_the_whole_tower():
    whole = _grid(60, 8)
    assert len(orjson.dumps(whole)) > SA.MAX_BYTES
    got, cur, pages = [], 0, 0
    while cur is not None:
        p = SA.page_floors(whole, cur)
        assert len(orjson.dumps(p)) <= SA.MAX_BYTES and p["floors"]
        assert {k: v for k, v in p.items() if k not in ("floors", "next_floor_cursor")} == {
            k: v for k, v in whole.items() if k != "floors"}  # fmt: skip
        got += p["floors"]
        cur, pages = p["next_floor_cursor"], pages + 1
    assert got == whole["floors"] and pages > 1
    small = _grid(3, 2)
    assert SA.page_floors(small, 0) == {**small, "next_floor_cursor": None}
    with pytest.raises(ApiError) as e:
        SA.page_floors(small, 99)
    assert e.value.status_code == 422 and e.value.code == "BAD_FILTER"


def test_the_routes_are_in_the_owner_app_openapi():
    spec = requests.get(f"{API}/openapi.json", timeout=60).json()["paths"]
    for p in ("/api/owner-app/v1/sales/projects", "/api/owner-app/v1/sales/projects/{project_id}/towers",
              "/api/owner-app/v1/sales/towers/{block_id}/grid", "/api/owner-app/v1/sales/flats/{flat_id}/card"):  # fmt: skip
        assert set(spec[p]) == {"get"}
        assert spec[p]["get"]["tags"] == ["owner-app"]
