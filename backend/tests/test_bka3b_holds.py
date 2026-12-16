"""Phase BKA3b (P09): flat holds on the owner app. Route-level rules and the refusal / not-stored rules here; the lab
(tools/lab/bka3b_lab.py) proves app = website twins (Q-1465), races (Q-1466) and JRN-899…904 on scratch copies."""

import asyncio

import pytest
import requests

from core.errors import ApiError
from routers import owner_app_holds as H
from routers import owner_app_writer as W
from tests.test_a3_status import API
from tests.test_bka3a_customers import D, _req, store  # noqa: F401  (the fixture)

S = "/owner-app/v1/sales"
ROUTES = [("GET", S + "/hold-reasons"), ("GET", S + "/flats/f1/hold"), ("POST", S + "/flats/f1/hold"),
          ("POST", S + "/flats/f1/release"), ("POST", S + "/flats/f1/undo")]  # fmt: skip


@pytest.mark.parametrize("m,path", ROUTES)
def test_every_hold_route_needs_a_linked_phone(m, path):
    r = requests.request(m, f"{API}{path}", json={}, timeout=30)
    assert r.status_code == 401 and r.json()["code"] == "LINK_REVOKED"


def test_the_routes_are_in_the_owner_app_openapi():
    spec = requests.get(f"{API}/openapi.json", timeout=60).json()["paths"]
    for m, p in ROUTES:
        assert spec["/api" + p.replace("/f1", "/{flat_id}")][m.lower()]["tags"] == ["owner-app"], p


@pytest.mark.parametrize(
    "code,status",
    [("NO_CHANGE", 409), ("NOT_YOUR_HOLD", 409), ("LOCKED", 409), ("NOT_MANUAL", 409), ("VERSION", 409),
     ("PERMISSION", 403)],
)  # fmt: skip
def test_a_skipped_flat_is_the_websites_own_refusal(code, status):
    s = {"flat_id": "f1", "flat_number": "A-101", "code": code, "reason": "already Hold"}
    with pytest.raises(ApiError) as e:
        H._refuse({"changed": [], "skipped": [s]})
    assert e.value.status_code == status and e.value.extra == {"skipped": s}
    assert e.value.code == ("PERMISSION_DENIED" if code == "PERMISSION" else code)
    assert not W.stored(e.value.status_code, e.value.code)  # a retry is real


def test_already_yours_answers_200_and_the_key_keeps_nothing(store):  # noqa: F811
    log = []

    async def call():
        log.append(1)
        raise W.Unstored({"status": "Hold", "detail": {"by": "Owner"}})

    a = asyncio.run(W.run(_req({"a": 1}, "k-mine0001"), D, call))
    b = asyncio.run(W.run(_req({"a": 1}, "k-mine0001"), D, call))
    assert (a.status_code, b.status_code, len(log), store.rows) == (200, 200, 2, {})
    assert "idempotent-replay" not in b.headers
