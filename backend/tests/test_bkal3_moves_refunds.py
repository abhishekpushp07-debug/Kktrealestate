"""BKA-LIFE L3: transfer, swap and complete (the L1 factory) and refund pay call the website's own handlers with
nothing of their own but the right, the body and the PIN stamp; the refunds list takes the website's right (the booking refunds read is BKA3d's)."""

import ast
import inspect
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "routers" / "owner_app_refunds.py"
ROUTES = {
    ("POST", "/api/owner-app/v1/sales/bookings/{booking_id}/transfer"),
    ("POST", "/api/owner-app/v1/sales/bookings/{booking_id}/swap"),
    ("POST", "/api/owner-app/v1/sales/bookings/{booking_id}/complete"),
    ("GET", "/api/owner-app/v1/sales/bookings/{booking_id}/refunds"),
    ("GET", "/api/owner-app/v1/sales/refunds"),
    ("POST", "/api/owner-app/v1/sales/refunds/{refund_id}/pay"),
}


def test_the_l3_routes_are_mounted():  # the booking refunds read: BKA3d's
    from server import app

    have = {(m, r.path) for r in app.routes for m in getattr(r, "methods", ())}
    assert ROUTES <= have


def test_refund_pay_right_body_pin_then_the_website_handler_and_nothing_else():
    tree = ast.parse(SRC.read_text())
    call = next(n for n in ast.walk(tree) if isinstance(n, ast.AsyncFunctionDef) and n.name == "call")
    src = ast.unparse(call)
    at = [src.index(x) for x in ("need(", "model(", "consume_pin(", "PR.pay_refund_ep(")]
    assert at == sorted(at), src
    assert "get_or_404(" not in src and "ensure_project_access(" not in src, src


def test_transfer_swap_complete_use_the_l1_factory_with_the_websites_rights():
    from routers import bookings as BK
    from routers import owner_app_lifecycle as LC

    want = {"transfer": (BK.transfer_booking, "sales.booking.transfer"), "swap": (BK.swap_bookings, "sales.booking.transfer"),
            "complete": (BK.complete_booking, "sales.booking.edit")}  # fmt: skip
    for verb, (handler, right) in want.items():
        dep = inspect.signature(handler).parameters["user"].default.dependency
        assert dep.perm_code == right, verb
    src = Path(LC.__file__).read_text()
    for verb, (handler, right) in want.items():
        assert f'_write("{right}", BK.' in src and f"BK.{handler.__name__}" in src, verb
