"""5S regression: every money tile on the reports hub equals its report's total (a middleware swap once showed 4 as ₹0)."""

import httpx

from tools.hub_tieout import check


def test_hub_money_tiles_tie_to_their_reports(base_url, admin_headers):
    with httpx.Client(base_url=base_url, timeout=300, headers=admin_headers) as c:
        assert check(c) == []
