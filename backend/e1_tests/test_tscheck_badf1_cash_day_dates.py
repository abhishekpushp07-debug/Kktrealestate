"""BADF1: cash-day lone date_to / lone date_from load; a real >92-day range is 422 BAD_FILTER.
Creates its own lab link and revokes it at the end."""
from datetime import date, timedelta

from ap1_helpers import c, link_and_approve, revoke, OA


def test_cash_day_date_rules():
    h = c()
    lid, key, ah = link_and_approve(h)
    try:
        k = {"Authorization": "Bearer " + key}
        y = (date.today() - timedelta(days=1)).isoformat()
        f120 = (date.today() - timedelta(days=120)).isoformat()
        r = h.get(OA + "/reports/cash-day", params={"level": "company", "date_to": y}, headers=k)
        assert r.status_code == 200, r.text[:300]
        r = h.get(OA + "/reports/cash-day", params={"level": "company", "date_from": f120}, headers=k)
        assert r.status_code == 200, r.text[:300]
        r = h.get(OA + "/reports/cash-day", params={"level": "company", "date_from": f120, "date_to": y}, headers=k)
        assert r.status_code == 422, r.text[:300]
        assert "BAD_FILTER" in r.text, r.text[:300]
    finally:
        assert revoke(h, lid, ah).status_code == 200
