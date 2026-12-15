"""Phase BKA5a (P12): payments on the owner app. Route-level rules and the order inside each write (the right, the body,
the project, then the PIN stamp, then the website handler). The lab (tools/lab/bka5a_lab.py, bka5a_fin.py) proves the
twins, the reads and P5, races, replays, receipt numbers, a lock mid-payment and FIN parity."""

import asyncio

import pytest
import requests
from fastapi.exceptions import RequestValidationError

from core.errors import ApiError
from routers import owner_app_payments as P
from tests.test_a3_status import API

S = "/owner-app/v1/sales"
ROUTES = [("GET", S + "/payments"), ("GET", S + "/payments/summary"), ("GET", S + "/payments/demands"),
          ("GET", S + "/payments/cheques-in-hand"), ("GET", S + "/payments/p1"), ("POST", S + "/payments/allocation-preview"),
          ("GET", S + "/payment-modes"), ("GET", S + "/bank-accounts"), ("POST", S + "/payments"),
          ("POST", S + "/payments/p1/clear"), ("POST", S + "/payments/p1/bounce"), ("POST", S + "/payments/p1/reverse")]  # fmt: skip


@pytest.mark.parametrize("m,path", ROUTES)
def test_every_payment_route_needs_a_linked_phone(m, path):
    r = requests.request(m, f"{API}{path}", json={}, timeout=30)
    assert r.status_code == 401 and r.json()["code"] == "LINK_REVOKED"


def test_the_routes_are_in_the_owner_app_openapi():
    spec = requests.get(f"{API}/openapi.json", timeout=60).json()["paths"]
    for m, p in ROUTES:
        assert spec["/api" + p.replace("/p1", "/{payment_id}")][m.lower()]["tags"] == ["owner-app"], p


WU = {"id": "u1", "company_id": "co1", "permissions": ["finance.payment.create", "finance.cheque.clear"],
      "project_scope": ["pr1"]}  # fmt: skip
D = ({"id": "L1", "company_id": "co1"}, WU)
BODY = {"booking_id": "b1", "amount": 100, "payment_date": "2026-01-02", "payment_mode_id": "m1"}


@pytest.fixture
def seen(monkeypatch):
    log = []

    async def run(request, d, call, status=200):
        return await call()

    async def pin(link, what="this booking"):
        log.append(("pin", what))

    async def post(b, request, user, k):
        log.append(("website", b.booking_id, k))
        return {"ok": True}

    async def clear(pid, request, user):
        log.append(("clear", pid))
        return {"ok": True}

    async def pay(coll, pid, label, extra):
        if pid == "gone":
            raise ApiError(404, "Payment not found", "NOT_FOUND")
        return {"id": pid, "project_id": "pr2" if pid == "other" else "pr1"}

    for k, v in {"run": run, "consume_pin": pin, "get_or_404": pay, "web_user": lambda u: u}.items():
        monkeypatch.setattr(P, k, v)
    monkeypatch.setattr(P.PY, "post_payment", post)
    monkeypatch.setattr(P.PY, "clear_payment", clear)
    return log


def _go(c):
    return asyncio.new_event_loop().run_until_complete(c)


def test_record_checks_then_spends_the_pin_then_calls_the_website(seen):
    assert _go(P.record(None, BODY, D)) == {"ok": True}
    assert seen == [("pin", "this payment"), ("website", "b1", None)]


def test_no_right_is_the_websites_403_and_keeps_the_pin(seen):
    with pytest.raises(ApiError) as e:
        _go(P.record(None, BODY, (D[0], {**WU, "permissions": []})))
    assert (e.value.status_code, e.value.code) == (403, "PERMISSION_DENIED") and seen == []


def test_a_bad_body_is_a_422_and_keeps_the_pin(seen):
    with pytest.raises(RequestValidationError):
        _go(P.record(None, {**BODY, "amount": 0}, D))
    assert seen == []


def test_clear_another_projects_cheque_is_404_and_keeps_the_pin(seen):
    with pytest.raises(ApiError) as e:
        _go(P.clear("other", None, D))
    assert e.value.status_code == 404 and seen == []
    with pytest.raises(ApiError):
        _go(P.clear("gone", None, D))
    assert seen == []
    _go(P.clear("p1", None, D))
    assert seen == [("pin", "this payment"), ("clear", "p1")]
