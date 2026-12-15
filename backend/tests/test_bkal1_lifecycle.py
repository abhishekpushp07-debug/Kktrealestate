"""BKA-LIFE L1: the owner-app lifecycle wrappers call the website's own handlers, the scope load runs before the PIN."""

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


def test_the_scope_load_comes_before_the_pin_and_the_handler():
    tree = ast.parse(SRC.read_text())
    call = next(n for n in ast.walk(tree) if isinstance(n, ast.AsyncFunctionDef) and n.name == "call")
    src = ast.unparse(call)
    at = [src.index(x) for x in ("need(", "model(", "BK._load(", "consume_pin(", "handler(")]
    assert at == sorted(at), src
