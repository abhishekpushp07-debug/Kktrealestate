"""BKA-LIFE L2 (+ r1): the owner-app waiver wrappers call the website's own handlers (routers/waivers.py) with nothing
of their own but the right, the body and the PIN stamp: approve and cancel always, the Owner's own (self-approved)
request, never reject."""

import ast
import asyncio
from pathlib import Path

import pytest

from core.errors import ApiError

SRC = Path(__file__).resolve().parents[1] / "routers" / "owner_app_waivers.py"
ROUTES = {
    ("GET", "/api/owner-app/v1/sales/waivers"),
    ("GET", "/api/owner-app/v1/sales/waiver-register"),
    ("POST", "/api/owner-app/v1/sales/waivers"),
    ("POST", "/api/owner-app/v1/sales/waivers/{waiver_id}/approve"),
    ("POST", "/api/owner-app/v1/sales/waivers/{waiver_id}/reject"),
    ("POST", "/api/owner-app/v1/sales/waivers/{waiver_id}/cancel"),
}


def _calls() -> list[str]:
    tree = ast.parse(SRC.read_text())
    return [ast.unparse(n) for n in ast.walk(tree) if isinstance(n, ast.AsyncFunctionDef) and n.name == "call"]


def test_the_six_routes_are_mounted():
    from server import app

    have = {(m, r.path) for r in app.routes for m in getattr(r, "methods", ())}
    assert ROUTES <= have


def test_the_stamp_comes_after_the_right_and_the_body_and_before_the_handler():
    calls = _calls()
    assert len(calls) == 4, calls
    with_pin = [c for c in calls if "consume_pin(" in c]
    assert len(with_pin) == 3 and not any("reject_waiver(" in c for c in with_pin), calls
    for c in with_pin:
        assert c.index("need(") < c.index("consume_pin(") < c.index("await WV."), c
    assert "_is_owner(wu)" in next(c for c in with_pin if "request_waiver(" in c)  # the website's own test


def test_nothing_runs_before_the_handler_but_the_right_and_the_body():
    for c in _calls():
        assert "get_or_404(" not in c and "_load(" not in c and "ensure_project_access(" not in c, c
        assert c.index("need(") < c.index("await WV."), c


RIGHTS = ["finance.waiver.request", "finance.waiver.approve", "finance.waiver.cancel", "finance.waiver.view"]
REQ = {"booking_id": "b1", "target": {"kind": "share", "share": "Account"}, "amount": 100, "reason": "lab waiver"}


@pytest.fixture
def seen(monkeypatch):
    """No PIN stamp on the phone: consume_pin answers 401; the website handlers only log that they ran (a write)."""
    from routers import owner_app_waivers as W
    from routers import waivers as WV

    log = []

    async def run(request, d, call, status=200):
        return await call()

    async def no_stamp(link, what="this booking"):
        raise ApiError(401, "Enter your PIN first", "PIN_REQUIRED")

    def handler(name):
        async def h(*a):
            log.append(name)
            return {"ok": True}

        return h

    monkeypatch.setattr(W, "run", run)
    monkeypatch.setattr(W, "consume_pin", no_stamp)
    monkeypatch.setattr(W, "web_user", lambda u: u)
    for name in ("request_waiver", "approve_waiver", "reject_waiver", "cancel_waiver"):
        monkeypatch.setattr(WV, name, handler(name))
    return W, log


def _d(role):
    return (
        {"id": "L1", "company_id": "co1"},
        {"id": "u1", "company_id": "co1", "role_name": role, "permissions": RIGHTS},
    )


def _call(coro):
    try:
        return asyncio.run(coro)
    except ApiError as e:
        return e.status_code, e.code


def test_l2r1_the_owners_own_request_needs_a_stamp_others_get_the_websites_answer(seen):
    W, log = seen
    assert _call(W.request_waiver(None, dict(REQ), _d("Super Admin"))) == (401, "PIN_REQUIRED") and log == []
    assert _call(W.request_waiver(None, dict(REQ), _d("Accounts"))) == {"ok": True} and log == ["request_waiver"]


def test_l2r1_cancel_always_needs_a_stamp_reject_never(seen):
    W, log = seen
    assert _call(W.cancel_waiver("w1", None, {"reason": "undo"}, _d("Super Admin"))) == (401, "PIN_REQUIRED")
    assert _call(W.approve_waiver("w1", None, _d("Super Admin"))) == (401, "PIN_REQUIRED") and log == []
    assert _call(W.reject_waiver("w1", None, {"reason": "not needed"}, _d("Super Admin"))) == {"ok": True}
    assert log == ["reject_waiver"]
