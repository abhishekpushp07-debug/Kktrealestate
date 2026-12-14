"""Phase BKA3c (P10): booking create on the owner app. Route-level rules, the PIN stamp and the create order here, plus
the website's create rolling back whole when a step inside its unit of work fails (test level only: a monkeypatched
step, no product change). The lab (tools/lab/bka3c_lab.py) proves twins, races, replays, numbers and FIN parity."""

import asyncio
from datetime import UTC, date, datetime, timedelta

import pytest
import requests

from core.errors import ApiError
from routers import owner_app_bookings as B
from tests.flat_claims import own_flats
from tests.test_a3_status import API, _cust

S = "/owner-app/v1/sales"
ROUTES = [("POST", S + "/bookings"), ("GET", S + "/settings/bookings"), ("GET", S + "/parking"),
          ("GET", S + "/sales-users"), ("POST", S + "/parking/p1/attach"), ("POST", S + "/parking/p1/detach")]  # fmt: skip


@pytest.mark.parametrize("m,path", ROUTES)
def test_every_booking_route_needs_a_linked_phone(m, path):
    r = requests.request(m, f"{API}{path}", json={}, timeout=30)
    assert r.status_code == 401 and r.json()["code"] == "LINK_REVOKED"


def test_the_routes_are_in_the_owner_app_openapi():
    spec = requests.get(f"{API}/openapi.json", timeout=60).json()["paths"]
    for m, p in ROUTES:
        assert spec["/api" + p.replace("/p1/", "/{slot_id}/")][m.lower()]["tags"] == ["owner-app"], p


class Links:
    """owner_app_links, in memory: find_one_and_update is atomic like Mongo's (one awaitable step)."""

    def __init__(self, at):
        self.doc = {"id": "L1", "company_id": "co1", "status": "linked", "pin_ok_at": at}

    async def find_one_and_update(self, q, u, projection=None):
        d = self.doc
        ok = all(d.get(k) == v for k, v in q.items() if k != "pin_ok_at") and d.get("pin_ok_at") is not None
        if not ok or d["pin_ok_at"] < q["pin_ok_at"]["$gte"]:
            return None
        d.pop("pin_ok_at")
        return {"_id": 1}


LINK = {"id": "L1", "company_id": "co1"}


def _consume(monkeypatch, at):
    store = Links(at)
    monkeypatch.setattr(B.db, "owner_app_links", store, raising=False)
    return store


def test_a_fresh_stamp_allows_one_create(monkeypatch):
    _consume(monkeypatch, datetime.now(UTC) - timedelta(seconds=30))

    async def two():
        return await asyncio.gather(B.consume_pin(LINK), B.consume_pin(LINK), return_exceptions=True)

    got = asyncio.run(two())
    assert got.count(None) == 1 and [e.code for e in got if isinstance(e, ApiError)] == ["PIN_REQUIRED"]


def test_an_old_or_missing_stamp_is_pin_required(monkeypatch):
    for at in (datetime.now(UTC) - timedelta(seconds=B.PIN_S + 5), None):
        _consume(monkeypatch, at)
        with pytest.raises(ApiError) as e:
            asyncio.run(B.consume_pin(LINK))
        assert (e.value.status_code, e.value.code) == (401, "PIN_REQUIRED")


def test_the_stamp_is_used_only_after_the_right_and_the_body(monkeypatch):
    used, made = [], []

    async def consume(link):
        used.append(1)

    async def create(b, request, wu):
        made.append(b.flat_id)
        return {"id": "b1"}

    async def run(request, d, call, status=200):
        return await call()

    monkeypatch.setattr(B, "consume_pin", consume)
    monkeypatch.setattr(B.BK, "create_booking", create)
    monkeypatch.setattr(B, "run", run)
    monkeypatch.setattr(B, "web_user", lambda u: u)
    d = (LINK, {"id": "u", "permissions": []})
    with pytest.raises(ApiError):  # no right → 403, the stamp kept
        asyncio.run(B.create(None, {"flat_id": "f1"}, d))
    d = (LINK, {"id": "u", "permissions": ["sales.booking.create"]})
    with pytest.raises(Exception):  # a bad body → 422, the stamp kept
        asyncio.run(B.create(None, {"flat_id": 5}, d))
    assert used == [] and made == []
    body = {
        "flat_id": "f1",
        "customer_id": "c1",
        "booking_date": date.today().isoformat(),
        "agreement_value": 100,
        "cash_agreed": 60,
        "account_agreed": 40,
    }
    assert asyncio.run(B.create(None, body, d)) == {"id": "b1"} and used == [1] and made == ["f1"]


pytestmark_rollback = pytest.mark.asyncio(loop_scope="module")


@pytestmark_rollback
async def test_the_websites_create_rolls_back_whole_when_a_step_inside_it_fails(monkeypatch, admin_headers):
    """All-or-nothing (REQ-1516) at test level: the number-taking insert succeeds, then the unit of work fails →
    no booking, the flat untouched, the number free again (the next booking takes it: no gap)."""
    from httpx import ASGITransport, AsyncClient

    import db as dbm
    from server import app
    from services import booking_series
    from tests.test_phase_a1a_powerful import _db

    dbm.client._io_loop = None  # 3S: the shared client may be bound to an earlier module's loop
    f = own_flats(API, admin_headers, 1)[0]
    cust = _cust(admin_headers)[0]["id"]
    p = f["price"]
    body = {"flat_id": f["id"], "customer_id": cust, "booking_date": date.today().isoformat(), "agreement_value": p,
            "cash_agreed": round(p * 0.6, 2), "account_agreed": round(p - round(p * 0.6, 2), 2)}  # fmt: skip
    before = _db().flats.find_one({"id": f["id"]}, {"_id": 0, "status": 1, "version": 1})
    real, took = booking_series.insert_numbered, []

    async def then_fail(*a, **k):
        await real(*a, **k)
        took.append(a[0]["booking_number"])
        raise RuntimeError("test: a step inside the unit of work fails")

    monkeypatch.setattr(booking_series, "insert_numbered", then_fail)
    async with AsyncClient(transport=ASGITransport(app=app, raise_app_exceptions=False), base_url="http://t") as c:
        r = await c.post("/api/bookings", json=body, headers=admin_headers)
    monkeypatch.undo()
    assert r.status_code == 500 and took
    assert _db().bookings.count_documents({"flat_id": f["id"]}) == 0
    assert _db().flats.find_one({"id": f["id"]}, {"_id": 0, "status": 1, "version": 1}) == before
    r = requests.post(f"{API}/bookings", json=body, headers=admin_headers, timeout=120)
    assert r.status_code == 201, r.text
    assert r.json()["booking_number"] == took[0]  # the same number: no gap
