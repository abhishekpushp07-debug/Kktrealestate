"""Phase BKA3a (P08): customers on the owner app + the writer lane. Route-level rules and the idempotency rules here (a fake
store); the lab (tools/lab/bka3a_lab.py) proves app = website twins (Q-1457), replays (Q-1458), gap-free numbers
(Q-1459) and JRN-885…892 on scratch copies."""

import asyncio

import orjson
import pytest
import requests
from fastapi import HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pymongo.errors import DuplicateKeyError
from starlette.requests import Request

from core.errors import ApiError
from routers import customers as CU
from routers import owner_app_writer as W
from tests.test_a3_status import API

C = "/owner-app/v1/sales/customers"
ROUTES = [("GET", C), ("GET", C + "/check-duplicate"), ("GET", C + "/c1"), ("POST", C), ("PATCH", C + "/c1"),
          ("POST", C + "/c1/kyc/upload-url"), ("POST", C + "/c1/kyc/uploads/u1/confirm"), ("POST", C + "/c1/kyc/uploads"),
          ("PUT", C + "/c1/kyc/uploads/u1/parts/1"), ("POST", C + "/c1/kyc/uploads/u1/complete")]  # fmt: skip


@pytest.mark.parametrize("m,path", ROUTES)
def test_every_customer_route_needs_a_linked_phone(m, path):
    r = requests.request(m, f"{API}{path}", json={}, timeout=30)
    assert r.status_code == 401 and r.json()["code"] == "LINK_REVOKED"


def test_the_routes_are_in_the_owner_app_openapi():
    spec = requests.get(f"{API}/openapi.json", timeout=60).json()["paths"]
    for m, p in ROUTES:
        p = "/api" + p.replace("/c1", "/{customer_id}").replace("/u1", "/{upload_id}").replace("/parts/1", "/parts/{n}")
        assert spec[p][m.lower()]["tags"] == ["owner-app"], p


@pytest.mark.parametrize(
    "status,code,keep",
    [(200, None, True), (201, None, True), (422, "VALIDATION_ERROR", True), (409, "DUPLICATE_PHONE", True),
     (409, "DUPLICATE_PAN", True), (409, "VERSION_CONFLICT", True), (400, "NO_CHANGES", True), (413, "FILE_TOO_LARGE", True),
     (415, "FILE_TYPE_NOT_ALLOWED", True), (401, "LINK_REVOKED", False), (403, "PERMISSION_DENIED", False),
     (404, "NOT_FOUND", False), (409, "LOCKED", False), (409, "IDEMPOTENCY_IN_PROGRESS", False), (409, "UPLOAD_INCOMPLETE", False),
     (409, "SLOT_TAKEN", False), (423, "PIN_LOCKED", False), (429, "SLOW_DOWN", False), (500, "ERROR", False),
     (502, "STORAGE_ERROR", False), (503, "QUERY_TIMEOUT", False)],
)  # fmt: skip
def test_the_store_table(status, code, keep):
    assert W.stored(status, code) is keep


def test_the_body_is_checked_with_the_websites_own_model():
    with pytest.raises(RequestValidationError) as e:
        W.model(CU.CustomerIn, {"full_name": "A", "phone": "12"})
    assert {x["loc"][0] for x in e.value.errors()} == {"body"}
    assert W.model(CU.CustomerIn, {"full_name": "Asha Rao", "phone": "9876543210"}).full_name == "Asha Rao"


class Store:
    """The owner_app_idempotency collection, in memory (unique (company, link, key) like the real index)."""

    def __init__(self):
        self.rows = {}

    @staticmethod
    def k(q):
        return q["company_id"], q["link_id"], q["key"]

    async def insert_one(self, doc):
        if self.k(doc) in self.rows:
            raise DuplicateKeyError("dup")
        self.rows[self.k(doc)] = dict(doc)

    async def find_one(self, q, _p=None):
        r = self.rows.get(self.k(q))
        return dict(r) if r else None

    async def update_one(self, q, u):
        self.rows[self.k(q)].update(u["$set"])

    async def delete_one(self, q):
        r = self.rows.get(self.k(q))
        if r and r["state"] == q.get("state", r["state"]):
            del self.rows[self.k(q)]


async def _http(request, e):
    return JSONResponse({"detail": e.detail, "code": getattr(e, "code", None)}, e.status_code)


async def _val(request, e):
    return JSONResponse({"code": "VALIDATION_ERROR"}, 422)


class App:
    exception_handlers = {HTTPException: _http, RequestValidationError: _val}


def _req(body: dict, key: str | None = "k-0000001", path=C):
    raw = orjson.dumps(body)
    hdr = [(b"content-type", b"application/json")] + ([(b"idempotency-key", key.encode())] if key else [])
    scope = {"type": "http", "method": "POST", "path": "/api" + path, "headers": hdr, "query_string": b"", "app": App()}

    async def receive():
        return {"type": "http.request", "body": raw, "more_body": False}

    return Request(scope, receive)


D = ({"id": "L1", "company_id": "co1"}, {})


@pytest.fixture
def store(monkeypatch):
    s = Store()
    monkeypatch.setattr(W.db, "owner_app_idempotency", s, raising=False)
    monkeypatch.setattr(W.cs, "LOCKED", set())
    return s


def _call(log, result=None, exc=None):
    async def call():
        log.append(1)
        await asyncio.sleep(0.05)
        if exc:
            raise exc
        return result

    return call


def test_a_replay_returns_the_first_answer_and_writes_nothing(store):
    log = []
    first = asyncio.run(W.run(_req({"a": 1}), D, _call(log, {"id": "c1", "n": 1}), 201))
    again = asyncio.run(W.run(_req({"a": 1}), D, _call(log, {"id": "c2"}), 201))
    assert (first.status_code, again.status_code, len(log)) == (201, 201, 1)
    assert again.body == first.body and again.headers["idempotent-replay"] == "true"


def test_the_same_json_in_another_key_order_is_the_same_body(store):
    log = []
    asyncio.run(W.run(_req({"a": 1, "b": 2}), D, _call(log, {"ok": 1})))
    asyncio.run(W.run(_req({"b": 2, "a": 1}), D, _call(log, {"ok": 2})))
    assert len(log) == 1


def test_no_key_and_a_changed_body(store):
    log = []
    with pytest.raises(ApiError) as e:
        asyncio.run(W.run(_req({"a": 1}, key=None), D, _call(log, {})))
    assert (e.value.status_code, e.value.code) == (428, "IDEMPOTENCY_KEY_REQUIRED")
    asyncio.run(W.run(_req({"a": 1}), D, _call(log, {})))
    with pytest.raises(ApiError) as e:
        asyncio.run(W.run(_req({"a": 2}), D, _call(log, {})))
    assert (e.value.status_code, e.value.code, len(log)) == (422, "IDEMPOTENCY_MISMATCH", 1)
    with pytest.raises(ApiError) as e:  # the same key on another route is another change
        asyncio.run(W.run(_req({"a": 1}, path=C + "/c1"), D, _call(log, {})))
    assert e.value.code == "IDEMPOTENCY_MISMATCH"


def test_a_business_refusal_is_kept_a_transient_one_is_not(store):
    log = []
    dup = ApiError(409, "Phone already on CUST-1", "DUPLICATE_PHONE")
    a = asyncio.run(W.run(_req({"a": 1}, "k-dup00001"), D, _call(log, exc=dup)))
    b = asyncio.run(W.run(_req({"a": 1}, "k-dup00001"), D, _call(log, {"ok": 1})))
    assert (a.status_code, b.status_code, b.body, len(log)) == (409, 409, a.body, 1)
    for i, e in enumerate([ApiError(403, "no", "PERMISSION_DENIED"), ApiError(429, "slow", "SLOW_DOWN"),
                           ApiError(409, "locked", "LOCKED"), ApiError(404, "gone", "NOT_FOUND")]):  # fmt: skip
        k = f"k-tr{i:06d}"
        assert asyncio.run(W.run(_req({"a": 1}, k), D, _call(log, exc=e))).status_code == e.status_code
        assert asyncio.run(W.run(_req({"a": 1}, k), D, _call(log, {"ok": 1}))).status_code == 200  # retried for real
    with pytest.raises(RuntimeError):
        asyncio.run(W.run(_req({"a": 1}, "k-crash001"), D, _call(log, exc=RuntimeError("db down"))))
    assert ("co1", "L1", "k-crash001") not in store.rows  # a 5xx: the same key can write after it


def test_locked_company_answers_409_and_runs_nothing(store):
    log = []
    W.cs.LOCKED.add("co1")  # the fixture's own set (monkeypatched)
    r = asyncio.run(W.run(_req({"a": 1}), D, _call(log, {"ok": 1})))
    assert (r.status_code, orjson.loads(r.body)["code"], log, store.rows) == (409, "LOCKED", [], {})


def test_concurrent_duplicates_make_one_write(store):
    log = []

    async def burst():
        return await asyncio.gather(*[W.run(_req({"a": 1}), D, _call(log, {"id": "c1"}), 201) for _ in range(20)])

    out = asyncio.run(burst())
    assert len(log) == 1 and {r.status_code for r in out} == {201} and len({r.body for r in out}) == 1


def test_the_audit_tag_is_set_only_inside_the_writer_lane(store):
    seen = []

    async def call():
        seen.append(W.VIA.get())
        return {}

    asyncio.run(W.run(_req({"a": 1}), D, call))
    assert seen == ["owner_app"] and W.VIA.get() is None


def test_the_app_tag_replaces_a_handlers_own_via_only_on_the_app_lane(monkeypatch):
    import events
    import utils

    sent = []

    async def publish(topic, payload):
        sent.append(payload["after"])

    monkeypatch.setattr(events.bus, "publish", publish)
    actor = {"id": "u1", "company_id": "co1"}
    rows = [{"x": 1, "via": "booking_wizard"}, {"x": 1}, None]

    async def both():
        for after in rows:  # the website's own call: untouched
            await utils.write_audit(actor, "a.b", "t", "e1", after=after)
        tok = utils.VIA.set("owner_app")
        try:
            for after in rows:  # the same handler on the app's writer lane
                await utils.write_audit(actor, "a.b", "t", "e1", after=after)
        finally:
            utils.VIA.reset(tok)

    asyncio.run(both())
    assert sent == [rows[0], rows[1], None, {"x": 1, "via": "owner_app"}, {"x": 1, "via": "owner_app"}, None]


def test_the_websites_idempotency_middleware_leaves_the_app_lane_alone():
    from infra import IdempotencyMiddleware

    seen = []

    async def call_next(request):
        seen.append(request.url.path)
        return JSONResponse({}, 429)

    mw = IdempotencyMiddleware(app=None)
    r = asyncio.run(mw.dispatch(_req({"a": 1}), call_next))  # no claim row, no replay of a 429 later
    assert r.status_code == 429 and seen == ["/api" + C]
