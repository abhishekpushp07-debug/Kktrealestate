"""OA2-r5 (REQ-1289…1295): a flood of made-up tokens can never crowd the real Owner's phone out of the owner-app lane.
The real LoadShedMiddleware runs in front of a small app whose keyed route mimics routers/owner_app.device(): the real key
passes (and is marked known-good), any other token costs "DB work" and gets 401 LINK_REVOKED (and is marked known-bad)."""

import asyncio
import gc
import hashlib
import json
import time
import tracemalloc

import httpx
import pytest
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.responses import JSONResponse
from starlette.routing import Route

from services import loadshed

REAL = "real-owner-key-0001"
REVOKED = {"detail": "This phone is not linked", "code": "LINK_REVOKED", "request_id": None,
           "error": {"code": "LINK_REVOKED", "message": "This phone is not linked", "details": [], "request_id": None}}  # fmt: skip
SEEN = {"fake_calls": 0, "fake_now": 0, "fake_max": 0, "real_ok": 0, "revoked": set()}
_nop = lambda *_: None


def _key(request):
    h = request.headers.get("authorization") or ""
    return h[7:].strip() if h.lower().startswith("bearer ") else ""


async def _report(request):
    key = _key(request)
    if key == REAL and key not in SEEN["revoked"]:
        getattr(loadshed, "mark_good", _nop)(key)
        await asyncio.sleep(0.02)
        return JSONResponse({"ok": True})
    SEEN["fake_calls"] += 1
    SEEN["fake_now"] += 1
    SEEN["fake_max"] = max(SEEN["fake_max"], SEEN["fake_now"])
    try:
        await asyncio.sleep(0.15)  # the DB look-up a made-up key costs today
    finally:
        SEEN["fake_now"] -= 1
    getattr(loadshed, "mark_bad", _nop)(key)
    return JSONResponse(REVOKED, status_code=401)


async def _plain(request):
    return JSONResponse({"ok": True})


APP = Starlette(
    routes=[
        Route("/api/owner-app/v1/reports/{rid}", _report),
        Route("/api/owner-app/v1/health", _plain),
        Route("/api/owner-app/v1/link", _plain),
        Route("/api/dashboard/home", _plain),
    ],
    middleware=[Middleware(loadshed.LoadShedMiddleware)],
)


@pytest.fixture(autouse=True)
def lane(monkeypatch):
    monkeypatch.setattr(loadshed, "MAX_INFLIGHT", 64)
    monkeypatch.setattr(loadshed, "OA_MAX", 16, raising=False)
    monkeypatch.setattr(loadshed, "OA_PER_DEVICE", 4, raising=False)
    monkeypatch.setitem(loadshed.STATE, "degraded", False)
    monkeypatch.setitem(loadshed.STATE, "inflight", 0)
    for name in ("GOOD", "BAD", "LINKED"):
        if hasattr(loadshed, name):
            getattr(loadshed, name).clear()
    SEEN.update(fake_calls=0, fake_now=0, fake_max=0, real_ok=0, revoked=set())
    yield
    for name in ("GOOD", "BAD", "LINKED"):
        if hasattr(loadshed, name):
            getattr(loadshed, name).clear()


def _run(coro):
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


def _client():
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=APP), base_url="http://lab", timeout=30)


def _get(c, key, path="/api/owner-app/v1/reports/FIN-1"):
    return c.get(path, headers={"Authorization": "Bearer " + key})


async def _flood(c, stop, tokens=500, conc=10, fresh=False):
    """`tokens` distinct made-up tokens, `conc` callers each, re-trying as a bot would until `stop` is set."""
    got = []

    async def bot(i):
        k = 0
        while not stop.is_set():
            r = await _get(c, f"fresh-{i}-{k}" if fresh else f"fake-{(i + 100 * k) % tokens}-{'x' * 8}")
            k += 1
            got.append(r.status_code)
            await asyncio.sleep(0)

    tasks = [asyncio.create_task(bot(i)) for i in range(tokens * conc // 50)]  # 100 callers over 500 tokens
    return tasks, got


async def _real_device(c, n=60, conc=2):
    codes = []

    async def one():
        for _ in range(n // conc):
            r = await _get(c, REAL)
            codes.append(r.status_code)
            if r.status_code == 429:
                assert r.headers.get("retry-after") and r.json()["code"] == "SLOW_DOWN"
                await asyncio.sleep(0.05)  # the app's silent retry (README §10), shortened

    await asyncio.gather(*[one() for _ in range(conc)])
    return codes


def test_fake_token_flood_cannot_crowd_out_the_real_phone():
    async def go():
        async with _client() as c:
            first = await _get(c, REAL)  # the phone's first verified call (Q-292 counts after it)
            stop = asyncio.Event()
            tasks, fakes = await _flood(c, stop)
            await asyncio.sleep(0.3)  # the flood is in full swing
            web = [await c.get("/api/dashboard/home") for _ in range(5)]
            codes = await _real_device(c)
            stop.set()
            await asyncio.gather(*tasks)
        return first, codes, fakes, web

    first, codes, fakes, web = _run(go())
    assert first.status_code == 200
    share = codes.count(200) / len(codes)
    assert share >= 0.95, f"the real phone got 200 for only {share:.0%} of its calls during the flood ({codes})"
    assert set(fakes) <= {401, 429}, f"fakes got {sorted(set(fakes))}"
    assert [r.status_code for r in web] == [200] * 5


def test_unverified_tokens_never_take_more_than_their_sub_lane():
    async def go():
        async with _client() as c:
            return await asyncio.gather(*[_get(c, f"fake-burst-{i}") for i in range(40)])

    rs = _run(go())
    assert SEEN["fake_max"] <= loadshed.OA_UNVERIFIED == 2
    assert {r.status_code for r in rs} == {401, 429}
    assert loadshed.snapshot()["owner_lane"]["unverified"]["slow_total"] >= 30


def test_known_bad_token_gets_a_prebuilt_401_with_no_route_work():
    async def go():
        async with _client() as c:
            r1 = await _get(c, "fake-once")
            n = SEEN["fake_calls"]
            again = [await _get(c, "fake-once") for _ in range(20)]
            plain = await _get(c, "fake-once", "/api/owner-app/v1/health")
            link = await _get(c, "fake-once", "/api/owner-app/v1/link")
            return r1, n, again, plain, link

    r1, n, again, plain, link = _run(go())
    assert r1.status_code == 401 and n == 1
    assert SEEN["fake_calls"] == 1, "a known-bad token reached the route (DB work) again"
    assert all(r.status_code == 401 and r.json() == REVOKED == r1.json() for r in again)
    assert plain.status_code == 200 and link.status_code == 200, "unkeyed routes must not answer from the bad cache"


def test_known_bad_expires(monkeypatch):
    monkeypatch.setattr(loadshed, "BAD_TTL_S", 0.05)

    async def go():
        async with _client() as c:
            await _get(c, "fake-ttl")
            await asyncio.sleep(0.1)
            await _get(c, "fake-ttl")

    _run(go())
    assert SEEN["fake_calls"] == 2


def test_a_just_issued_key_is_admitted_while_the_sub_lane_is_full():
    async def go():
        async with _client() as c:
            stop = asyncio.Event()
            tasks, _ = await _flood(c, stop)
            await asyncio.sleep(0.3)
            loadshed.mark_good(REAL)  # what poll_link does when it hands the key out
            codes = [(await _get(c, REAL)).status_code for _ in range(10)]
            stop.set()
            await asyncio.gather(*tasks)
            return codes

    assert _run(go()) == [200] * 10


def test_unlink_drops_known_good_at_once_and_the_real_auth_still_refuses():
    async def go():
        async with _client() as c:
            assert (await _get(c, REAL)).status_code == 200
            kh = hashlib.sha256(REAL.encode()).hexdigest()
            assert kh in loadshed.GOOD
            loadshed.forget(kh)  # services.owner_app.end() on unlink / revoke / lock
            SEEN["revoked"].add(REAL)
            assert kh not in loadshed.GOOD
            r = await _get(c, REAL)
            return r, kh

    r, kh = _run(go())
    assert r.status_code == 401 and r.json()["code"] == "LINK_REVOKED"
    assert kh in loadshed.BAD and kh not in loadshed.GOOD


def test_caches_hold_hashes_only_and_stay_bounded():
    for i in range(50_000):
        loadshed.mark_bad(f"fake-bound-{i}")
    assert len(loadshed.BAD) == min(50_000, loadshed.BAD_MAX)
    loadshed.mark_good(REAL)
    keys = list(loadshed.GOOD) + list(loadshed.BAD)
    assert all(len(k) == 64 and int(k, 16) >= 0 for k in keys)
    assert REAL not in keys and not any(k.startswith("fake-") for k in keys)


def test_a_million_distinct_fakes_stay_within_the_memory_bound():
    gc.collect()
    tracemalloc.start()
    base = tracemalloc.get_traced_memory()[0]
    t0 = time.perf_counter()
    for i in range(1_000_000):
        loadshed.mark_bad(f"f{i}")
    took = time.perf_counter() - t0
    used = tracemalloc.get_traced_memory()[0] - base
    tracemalloc.stop()
    assert len(loadshed.BAD) == loadshed.BAD_MAX
    assert used < 4 * 1024 * 1024, f"the bad cache holds {used / 1e6:.1f} MB after 1M distinct fakes"
    print(f"1M fakes: {took:.1f} s, bad cache {used / 1e6:.2f} MB for {len(loadshed.BAD)} entries")


def test_snapshot_shows_the_sub_lane_and_the_caches():
    lane = loadshed.snapshot()["owner_lane"]
    assert set(lane["unverified"]) == {"inflight", "cap", "slow_total"}
    assert {"known_good", "known_bad", "bad_total"} <= set(lane)
    assert json.dumps(lane)


def test_after_a_restart_a_linked_key_is_in_the_main_lane_even_under_never_repeating_fakes():
    """Known-good starts empty after a restart; never-repeating made-up tokens keep the unverified sub-lane full forever.
    The linked keys' hashes (refreshed from the DB by routers.owner_app.lane_keys_loop) put the real phone in the main lane."""

    async def go(linked):
        async with _client() as c:
            stop = asyncio.Event()
            tasks, fakes = await _flood(c, stop, fresh=True)
            await asyncio.sleep(0.3)
            if linked:
                loadshed.set_linked({hashlib.sha256(REAL.encode()).hexdigest()})
            codes = [(await _get(c, REAL)).status_code for _ in range(10)]
            stop.set()
            await asyncio.gather(*tasks)
            return codes, fakes

    codes, fakes = _run(go(True))
    assert codes == [200] * 10
    assert set(fakes) <= {401, 429}


def test_forget_drops_a_linked_key_at_once():
    kh = hashlib.sha256(REAL.encode()).hexdigest()
    loadshed.set_linked({kh, "b" * 64})
    loadshed.forget(kh)
    assert kh not in loadshed.LINKED and "b" * 64 in loadshed.LINKED
    assert loadshed.snapshot()["owner_lane"]["linked_keys"] == 1
