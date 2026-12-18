"""R0: a follow-up is Overdue / Today / Upcoming by one definition on every surface (sales-leads, v3 Follow-ups, Home,
lead page) — including when the cached report rows were built before the follow-up's time passed."""

import os
import sys
import uuid
from datetime import UTC, datetime, timedelta

import requests

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from services import clock, follow_up  # noqa: E402
from tests.conftest import BASE, BYPASS_TOKEN  # noqa: E402

API = f"{BASE}/api"
BYPASS = BYPASS_TOKEN


def test_helper_rules():
    now = datetime(2026, 11, 22, 6, 0, tzinfo=UTC)  # 11:30 IST
    with_as_of = clock.set_as_of(now.isoformat())
    try:
        assert follow_up.state("2026-11-22T05:30:00+00:00", now) == "Overdue"  # 11:00 IST, passed
        assert follow_up.state("2026-11-22T10:00:00+00:00", now) == "Today"  # 15:30 IST
        assert follow_up.state("2026-11-22T19:00:00+00:00", now) == "Upcoming"  # 00:30 IST tomorrow
        assert follow_up.state("2026-11-22", now) == "Today"  # date-only: due at end of the business day
        assert follow_up.state("2026-11-21", now) == "Overdue"
        assert follow_up.state("2026-11-23", now) == "Upcoming"
        assert follow_up.state(None, now) is None
        assert follow_up.days_late("2026-11-19T05:30:00+00:00", now) == 3
    finally:
        clock.AS_OF.reset(with_as_of)


def _surfaces(h, lid, num):
    v3 = requests.get(f"{API}/reports/v3/follow-ups", params={"page_size": 500}, headers=h, timeout=60).json()
    row = next(r for r in v3["rows"] if r["lead_number"] == num)
    wide = {"from_date": "2000-01-01", "to_date": "2099-12-31"}
    sl = requests.get(f"{API}/reports/sales-leads", params=wide, headers=h, timeout=60).json()["follow_ups_overdue"]
    home = requests.get(f"{API}/leads", params={"due_today": "true", "page_size": 1}, headers=h, timeout=30).json()
    lead = requests.get(f"{API}/leads", params={"page_size": 50}, headers=h, timeout=30)  # newest first
    page = next((x for x in lead.json()["items"] if x["id"] == lid), None)
    return row["follow_up_state"], v3["totals"]["fu"], sl, home["total"], page and page["follow_up_state"]


def test_every_surface_agrees_even_after_time_passes_on_cached_rows(admin_headers):
    h = dict(admin_headers)
    due = (datetime.now(UTC) + timedelta(minutes=30)).replace(microsecond=0)
    r = requests.post(
        f"{API}/leads",
        json={
            "name": f"FU test {uuid.uuid4().hex[:5]}",
            "phone": f"9{uuid.uuid4().int % 10**9:09d}",
            "source": "Walk-in",
        },
        headers=h,
        timeout=30,
    )
    assert r.status_code in (200, 201), r.text
    lid, num = r.json()["id"], r.json()["lead_number"]
    fu = requests.post(
        f"{API}/leads/{lid}/follow-ups",
        json={"note": "call back", "next_follow_up_at": due.isoformat()},
        headers=h,
        timeout=30,
    )
    assert fu.status_code in (200, 201), fu.text
    for label, at in (("before", None), ("after", due + timedelta(minutes=5))):
        hh = h | ({"X-As-Of": at.isoformat(), "X-Rate-Limit-Bypass": BYPASS} if at else {})
        st, tot, sl, home, page = _surfaces(hh, lid, num)
        expect = follow_up.state(due.isoformat(), at or datetime.now(UTC))
        if expect == "Today" or label == "after":
            assert st == expect, (label, st, expect)
        assert tot["Overdue"] == sl, (label, tot, sl)  # v3 == sales-leads
        assert home == tot["Overdue"] + tot["Today"], (label, home, tot)  # Home due = overdue + today
        if page is not None:
            assert page == st, (label, page, st)  # lead page shows the same state
