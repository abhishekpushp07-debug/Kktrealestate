"""BKA-LIFE L1: the owner-app lifecycle wrappers call the website's own handlers. No check of their own after the
right and the body: the handler's own order (e.g. correct's owner/admin check before the scope load) gives the
website's exact refusal."""

import ast
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "routers" / "owner_app_lifecycle.py"
ROUTES = {
    ("GET", "/api/owner-app/v1/sales/bookings/{booking_id}/cancellation-preview"),
    ("GET", "/api/owner-app/v1/sales/bookings/{booking_id}/agreement"),
    ("POST", "/api/owner-app/v1/sales/bookings/{booking_id}/cancel"),
    ("POST", "/api/owner-app/v1/sales/bookings/{booking_id}/agreement-signed"),
    ("POST", "/api/owner-app/v1/sales/bookings/{booking_id}/agreement-signed/correct"),
    ("POST", "/api/owner-app/v1/sales/bookings/{booking_id}/other-charges/demand"),
}


def test_the_six_routes_are_mounted():
    from server import app

    have = {(m, r.path) for r in app.routes for m in getattr(r, "methods", ())}
    assert ROUTES <= have


def test_the_pin_comes_after_the_right_and_the_body_and_nothing_else_runs_before_the_handler():
    tree = ast.parse(SRC.read_text())
    call = next(n for n in ast.walk(tree) if isinstance(n, ast.AsyncFunctionDef) and n.name == "call")
    src = ast.unparse(call)
    at = [src.index(x) for x in ("need(", "model(", "consume_pin(", "handler(")]
    assert at == sorted(at), src
    assert "_load(" not in src, src
