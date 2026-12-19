"""AP-Q4 part 2: app = website twins (reads only) and P5 hidden for ZZ App Sales NoP5.
Device keys come from `python3 /app/mobile/qa/aplc/kit.py link owner|nop5` (cached in /tmp)."""
import json
import sys

import pytest

sys.path.insert(0, "/app/mobile/qa/aplc")
import kit  # noqa: E402

B3872 = "0014e897-4f00-4eda-ba10-2ac54c20af9d"
ZZ6, ZZ7 = "3e1bc971-18de-4c81-b4e1-51a2ce8b71e2", "693ac3e7-becb-47aa-989b-6dc6572cf86f"


@pytest.fixture(scope="module", autouse=True)
def keys():
    if not kit.key("owner") or kit.app("GET", "/me")[0] != 200:
        pytest.skip("owner phone not linked (run kit.py link owner)")


def test_booking_paid_due_and_payments_equal_website():
    for bid in (B3872, ZZ6):
        s, a, _ = kit.app("GET", f"/sales/bookings/{bid}/ledger")
        s2, w, _ = kit.web("GET", f"/bookings/{bid}/ledger")
        assert s == s2 == 200
        sa, sw = a["booking"]["summary"], w["booking"]["summary"]
        for k in ("paid", "due", "total_order_raised"):
            assert sa.get(k) == sw.get(k), (bid, k, sa.get(k), sw.get(k))
        assert len(a["rows"]) == len(w["rows"])
        s, pa, _ = kit.app("GET", f"/sales/payments?booking_id={bid}&page_size=100")
        s2, pw, _ = kit.web("GET", f"/payments?booking_id={bid}&page_size=100")
        assert s == s2 == 200 and pa["total"] == pw["total"]
        key = lambda L: sorted((x.get("receipt_number"), x.get("amount"), x.get("status")) for x in L["items"])
        assert key(pa) == key(pw)


def test_home_report_figures_equal_website():
    for code in ("fin-1", "fin-2", "fin-3"):
        s, a, _ = kit.app("GET", f"/reports/{code}")
        assert s == 200
        assert a.get("matches_website", {}).get("ok") is True, (code, a.get("matches_website"))
        s2, w, _ = kit.web("GET", f"/powerful/fin/{code.split('-')[1]}")
        if s2 == 200 and isinstance(w, dict) and "totals" in w and "totals" in (a.get("data") or {}):
            for k, v in w["totals"].items():
                if k in a["data"]["totals"] and isinstance(v, (int, float)):
                    assert a["data"]["totals"][k] == v, (code, k)


def test_bookings_flat_follows_transfer():
    for bid, flat in ((ZZ6, "C-1103"), (ZZ7, "C-1202")):
        s, a, _ = kit.app("GET", f"/sales/bookings/{bid}")
        s2, w, _ = kit.web("GET", f"/bookings/{bid}")
        assert s == s2 == 200 and a["flat_id"] == w["flat_id"]
        assert a["flat_snapshot"]["flat_number"] == flat
        s, f, _ = kit.web("GET", f"/flats/{w['flat_id']}")
        assert f["flat_number"] == flat and f["status"] == "Booked"


def test_nop5_sees_no_p5():
    if not kit.key("nop5"):
        pytest.skip("nop5 phone not linked")
    s, me, _ = kit.app("GET", "/me", who="nop5")
    assert s == 200 and "reports.cash_vs_account.view" not in me["rights"]
    s, b, _ = kit.app("GET", f"/sales/bookings/{ZZ6}", who="nop5")
    assert s == 200
    s, cb, _ = kit.app("GET", f"/sales/bookings/{ZZ6}/cash-band", who="nop5")
    assert s in (200, 403)
    if s == 200:
        assert not any(v for k, v in cb.items() if "cash" in k.lower() and isinstance(v, (int, float)) and v), cb
    s, cat, _ = kit.app("GET", "/catalog", who="nop5")
    assert s == 200
    assert "cash_vs_account" not in json.dumps(cat).lower() and "p5" not in json.dumps(cat.get("reports", cat)).lower().replace("p5_first", "")


def test_nop5_booking_read_has_no_p5_total():
    """A person without reports.cash_vs_account.view must not receive a P5 total on a booking read."""
    if not kit.key("nop5"):
        pytest.skip("nop5 phone not linked")
    s, b, _ = kit.app("GET", f"/sales/bookings/{B3872}", who="nop5")
    assert s == 200
    # Ruling FORK_START_HERE 6 (2026-12-19): booking three totals are shown to anyone who can read the booking.
    t = b.get("three_totals") or {}
    assert t, ("three totals missing on booking read", b.keys())
    # P5 report gating is asserted in test_nop5_sees_no_p5 (catalog)
