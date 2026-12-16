"""BKA-LIFE L2: the owner-app waiver wrappers call the website's own handlers (routers/waivers.py) with nothing of
their own after the right and the body; the PIN stamp is on approve only (request, reject and cancel take none)."""

import ast
from pathlib import Path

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


def test_only_approve_spends_a_pin_stamp_after_the_right():
    calls = _calls()
    assert len(calls) == 3, calls
    with_pin = [c for c in calls if "consume_pin(" in c]
    assert len(with_pin) == 1 and "approve_waiver(" in with_pin[0], calls
    c = with_pin[0]
    assert c.index("need(") < c.index("consume_pin(") < c.index("approve_waiver("), c


def test_nothing_runs_before_the_handler_but_the_right_and_the_body():
    for c in _calls():
        assert "get_or_404(" not in c and "_load(" not in c and "ensure_project_access(" not in c, c
        target = "WV." if "WV." in c else "handler("
        assert c.index("need(") < c.index(target), c
