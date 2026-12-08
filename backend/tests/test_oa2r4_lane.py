"""OA2-r4 (REQ-1282…1288): owner-app calls run in their own bounded lane; a burst gets 429 SLOW_DOWN, never 503, and never takes
the website's in-flight capacity. Runs the real LoadShedMiddleware in front of a small app (no DB), with small caps."""

import asyncio
import json

import httpx
import pytest
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.responses import JSONResponse
from starlette.routing import Route

from services import loadshed

R7_503 = b'{"detail": "Server busy, retry shortly", "code": "OVERLOADED", "error": {"code": "OVERLOADED", "message": "Server busy, retry shortly"}}'
LIVE = {"owner": 0, "owner_max": 0}


async def _owner(request):
    LIVE["owner"] += 1
    LIVE["owner_max"] = max(LIVE["owner_max"], LIVE["owner"])
    try:
        await asyncio.sleep(float(request.query_params.get("s", "0.3")))
    finally:
        LIVE["owner"] -= 1
    return JSONResponse({"ok": True})


async def _web(request):
    await asyncio.sleep(float(request.query_params.get("s", "0.05")))
    return JSONResponse({"ok": True})


APP = Starlette(
    routes=[
        Route("/api/owner-app/v1/reports/{rid}", _owner),
        Route("/api/dashboard/home", _web),
        Route("/api/health", _web),
    ],
    middleware=[Middleware(loadshed.LoadShedMiddleware)],
)


@pytest.fixture(autouse=True)
def small_caps(monkeypatch):
    monkeypatch.setattr(loadshed, "MAX_INFLIGHT", 8)
    monkeypatch.setattr(loadshed, "OA_MAX", 4, raising=False)
    monkeypatch.setattr(loadshed, "OA_PER_DEVICE", 2, raising=False)
    monkeypatch.setattr(loadshed, "OA_UNVERIFIED", 99, raising=False)  # r5: these are real phones (no unverified cut)
    monkeypatch.setitem(loadshed.STATE, "degraded", False)
    monkeypatch.setitem(loadshed.STATE, "inflight", 0)
    LIVE.update(owner=0, owner_max=0)


def _run(coro):
    return asyncio.new_event_loop().run_until_complete(coro)


async def _burst(owner_keys, web_n=6, owner_s="0.3", web_s="0.05"):
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=APP), base_url="http://lab", timeout=30) as c:

        async def owner(key):
            return await c.get(
                "/api/owner-app/v1/reports/FIN-1", params={"s": owner_s}, headers={"Authorization": "Bearer " + key}
            )

        async def web():
            await asyncio.sleep(0.05)  # arrive while the owner burst is in flight
            return await c.get("/api/dashboard/home", params={"s": web_s})

        rs = await asyncio.gather(*[owner(k) for k in owner_keys], *[web() for _ in range(web_n)])
    return rs[: len(owner_keys)], rs[len(owner_keys) :]


def _owner_ok(rs):
    bad = [r.status_code for r in rs if r.status_code not in (200, 429)]
    slow = [r for r in rs if r.status_code == 429]
    assert not bad, f"owner-app got {bad} (must be 200 or 429 SLOW_DOWN only)"
    assert all(r.headers.get("retry-after") and r.json()["code"] == "SLOW_DOWN" for r in slow)
    assert any(r.status_code == 200 for r in rs)


def test_burst_from_one_device_owner_only_200_or_429_and_website_never_shed():
    owner, web = _run(_burst(["dev-one"] * 40))
    _owner_ok(owner)
    assert [r.status_code for r in web] == [200] * 6, "a website call was shed while owner-app calls ran"


def test_burst_from_many_devices_stays_in_a_bounded_lane():
    owner, web = _run(_burst([f"dev-{i}" for i in range(10) for _ in range(5)]))
    _owner_ok(owner)
    assert [r.status_code for r in web] == [200] * 6
    assert LIVE["owner_max"] <= 4, f"owner lane ran {LIVE['owner_max']} at once (lane is 4)"


def test_website_keeps_its_full_cap_while_the_owner_lane_is_full():
    # 4 long owner calls fill the lane; 8 website calls (= the website cap) must all be served
    owner, web = _run(_burst([f"dev-{i}" for i in range(4)], web_n=8, owner_s="0.5", web_s="0.2"))
    assert [r.status_code for r in owner] == [200] * 4
    assert [r.status_code for r in web] == [200] * 8, "owner-app in-flight calls took website capacity"


def test_degraded_shrinks_the_owner_lane_with_429_not_503(monkeypatch):
    monkeypatch.setitem(loadshed.STATE, "degraded", True)
    owner, _ = _run(_burst([f"dev-{i}" for i in range(12)], web_n=0))
    _owner_ok(owner)
    assert LIVE["owner_max"] <= 2


def test_idle_website_shedding_is_release7_exactly():
    async def go():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=APP), base_url="http://lab", timeout=30) as c:
            rs = await asyncio.gather(*[c.get("/api/dashboard/home", params={"s": "0.3"}) for _ in range(12)])
            probe = await c.get("/api/health")
        return rs, probe

    rs, probe = _run(go())
    shed = [r for r in rs if r.status_code == 503]
    assert sorted(r.status_code for r in rs) == [200] * 8 + [503] * 4
    assert all(r.content == R7_503 and r.headers["retry-after"] == "2" for r in shed)
    assert probe.status_code == 200


def test_snapshot_shows_the_owner_lane():
    snap = loadshed.snapshot()
    assert {"inflight", "cap", "max_inflight", "per_device", "slow_total"} <= set(snap["owner_lane"])
    assert json.dumps(snap)
