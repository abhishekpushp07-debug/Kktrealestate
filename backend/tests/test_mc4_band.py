"""MC4-b (REQ-1062, REQ-1063): the Cash band — tones at 75 % / 100 %, the exact lines, KKT has no band."""

import requests

from services import cash_band as cb
from tests.conftest import BASE, TEST_PASSWORD, session_token

API = f"{BASE}/api"


def test_tones_and_lines():
    lim = cb.LIMIT_PAISE
    assert cb.band(0)["tone"] == "green" and cb.band(int(lim * 0.749))["tone"] == "green"
    assert cb.band(int(lim * 0.75))["tone"] == "amber" and cb.band(lim - 1)["tone"] == "amber"
    assert cb.band(lim)["tone"] == "red" and cb.band(lim * 2)["percent"] == 200.0
    b = cb.band(1_23_456_00)
    assert b["line"] == ("Cash received for this booking: ₹1,23,456 of the ₹2,00,000 government limit "
                         "(Income-tax Act 2025, s.186)")  # fmt: skip
    assert (
        b["note"] == "Cash advances of ₹20,000 or more for property are not allowed under s.185 — check with your CA."
    )
    assert cb.inr(2_20_30_300) == "₹2,20,303" and cb.inr(99_00) == "₹99" and cb.inr(1_00_00_000_00) == "₹1,00,00,000"


def test_kkt_has_no_band():
    h = {"Authorization": f"Bearer {session_token('admin@kkt.in', TEST_PASSWORD)}"}
    bk = requests.get(f"{API}/bookings?limit=1", headers=h).json()["items"][0]["id"]
    assert requests.get(f"{API}/bookings/{bk}/cash-band", headers=h).json() == {"enabled": False}
