"""BADF1: the owner app's CASH-DAY with one date alone opens that day (a lone To before today answered BAD_FILTER)."""

import asyncio
from datetime import date

import pytest

from routers import owner_app as OA


@pytest.fixture
def seen(monkeypatch):
    got = []

    async def fake(d1, d2, wu):
        got.append((d1.isoformat(), d2.isoformat()))
        return {}

    monkeypatch.setattr(OA.RZ, "day_book_range", fake)
    monkeypatch.setattr(OA.clock, "today", lambda: date(2026, 12, 21))
    return got


@pytest.mark.parametrize(
    ("fd", "want"),
    [
        ({}, ("2026-12-21", "2026-12-21")),
        ({"date_to": "2026-12-20"}, ("2026-12-20", "2026-12-20")),
        ({"date_from": "2026-12-18"}, ("2026-12-18", "2026-12-18")),
        ({"date_from": "2026-12-01", "date_to": "2026-12-20"}, ("2026-12-01", "2026-12-20")),
    ],
)
def test_cash_day_dates(seen, fd, want):
    asyncio.run(OA._day_book({}, fd))
    assert seen == [want]
