"""Phase PAY1 (REQ-1560): the website's clear, bounce and reverse check the person's project scope right after loading
the payment — outside it is 404 NOT_FOUND and nothing is read further or written. The lab (tools/lab/pay1_lab.py) proves
Q-1510 / Q-1511 on a live-like copy."""

import asyncio

import pytest

from core.errors import ApiError
from routers import payments as W

PAY = {"id": "p1", "company_id": "co1", "project_id": "pr2", "booking_id": "b1", "status": "Pending"}
CASES = [(W.clear_payment, "Pending", ()), (W.bounce_payment, "Pending", (W.ReasonIn(reason="lab"),)),
         (W.reverse_payment, "Cleared", (W.ReasonIn(reason="lab"),))]  # fmt: skip


@pytest.fixture
def loads(monkeypatch):
    seen = []

    async def get_or_404(coll, _id, label, *a, **k):
        seen.append(label)
        if label != "Payment":
            raise AssertionError("read past the scope check")
        return dict(PAY)

    monkeypatch.setattr(W, "get_or_404", get_or_404)
    return seen


@pytest.mark.parametrize("fn,status,extra", CASES)
@pytest.mark.parametrize("scope", [["pr1"], ["pr1", "pr3"]])
def test_outside_the_scope_is_404_before_anything_else(loads, monkeypatch, fn, status, extra, scope):
    monkeypatch.setitem(PAY, "status", status)
    user = {"id": "u1", "company_id": "co1", "project_scope": scope}
    with pytest.raises(ApiError) as e:
        asyncio.run(fn("p1", *extra, request=None, user=user))
    assert (e.value.status_code, e.value.code) == (404, "NOT_FOUND") and loads == ["Payment"]


@pytest.mark.parametrize("fn,status,extra", CASES)
@pytest.mark.parametrize("scope", [["pr2"], ["pr1", "pr2"], ["*"]])
def test_inside_the_scope_goes_on_to_the_status_rule(loads, monkeypatch, fn, status, extra, scope):
    monkeypatch.setitem(PAY, "status", "Bounced")  # past the scope check, the handler's own status rule answers
    user = {"id": "u1", "company_id": "co1", "project_scope": scope}
    with pytest.raises(ApiError) as e:
        asyncio.run(fn("p1", *extra, request=None, user=user))
    assert e.value.status_code == 409 and loads == ["Payment"]
