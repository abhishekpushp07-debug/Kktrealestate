"""PAY2 (12.0.2, REQ-1690/1691): the website's payment date rules hold for every allocation mode. Pure model checks
(the owner-app payment wrapper validates its body with this same PaymentIn)."""

from datetime import timedelta

import pytest
from pydantic import ValidationError

from routers.payments import PaymentIn
from services import clock

BASE = {"booking_id": "b1", "amount": 1000, "payment_mode_id": "m1"}


def _msg(e: ValidationError) -> str:
    return e.errors()[0]["msg"]


@pytest.mark.parametrize("allocation", ["auto", "manual"])
def test_a_future_date_is_refused_in_every_mode_with_the_same_message(allocation):
    with pytest.raises(ValidationError) as e:
        PaymentIn(**BASE, payment_date=clock.today() + timedelta(days=1), allocation=allocation)
    assert _msg(e.value) == "Value error, payment_date cannot be in the future"
    with pytest.raises(ValidationError):
        PaymentIn(**BASE, payment_date="2099-01-01", allocation=allocation)


@pytest.mark.parametrize("allocation", ["auto", "manual"])
def test_today_and_the_past_are_accepted_as_before(allocation):
    for d in (clock.today(), clock.today() - timedelta(days=30)):
        assert PaymentIn(**BASE, payment_date=d, allocation=allocation).payment_date == d


def test_the_other_charge_line_rule_is_still_manual_only():
    """Listed for root, not changed (PAY2 asks first): auto allocation does not need other_charge_line_id."""
    PaymentIn(**BASE, payment_date=clock.today(), allocation="auto", against="OTHER_CHARGE")
    with pytest.raises(ValidationError):
        PaymentIn(**BASE, payment_date=clock.today(), allocation="manual", against="OTHER_CHARGE")
