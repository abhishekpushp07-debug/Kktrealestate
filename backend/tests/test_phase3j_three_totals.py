"""3J REQ-440: every booking record shows the same three totals — booking page, list, Customer 360, Bills raised booking view,
booking-level reports, Home period summary and the bookings CSV."""

import csv
import io

import requests

from tests.conftest import BASE

K = ("total_deal_value_paise", "total_agreement_value_paise", "total_p5_paise")
REPORTS = ("customer-status", "outstanding", "cash-vs-account", "discount-register", "booking-register")


def _bk(h, bid):
    return requests.get(f"{BASE}/api/bookings/{bid}", headers=h, timeout=60).json()


def test_three_totals_hold_their_laws_on_the_booking_page(admin_headers, anchor_booking):
    t = _bk(admin_headers, anchor_booking["id"])["three_totals"]
    assert all(isinstance(t[k], int) for k in K)
    if t["price_model"] == "new":
        assert t["total_deal_value_paise"] == t["total_agreement_value_paise"] + t["total_p5_paise"]


def test_list_customer360_and_bills_raised_show_the_same_figures(admin_headers, anchor_booking):
    b = _bk(admin_headers, anchor_booking["id"])
    want = {k: b["three_totals"][k] for k in K}
    items = requests.get(
        f"{BASE}/api/bookings", params={"search": b["booking_number"]}, headers=admin_headers, timeout=60
    ).json()["items"]
    assert {k: next(i for i in items if i["id"] == b["id"])["three_totals"][k] for k in K} == want
    c = requests.get(f"{BASE}/api/customers/{b['customer_id']}", headers=admin_headers, timeout=60).json()
    assert {k: next(x for x in c["bookings"] if x["id"] == b["id"])["three_totals"][k] for k in K} == want
    d = requests.get(
        f"{BASE}/api/demands/register",
        params={"customer": b["booking_number"], "basis": "raised"},
        headers=admin_headers,
        timeout=60,
    ).json()
    if d.get("row_count"):
        assert d["booking"]["id"] == b["id"]
        assert {k: d["booking"]["three_totals"][k] for k in K} == want


def test_booking_level_reports_carry_the_three_totals(admin_headers, anchor_booking):
    b = _bk(admin_headers, anchor_booking["id"])
    want = [b["three_totals"][k] for k in K]
    for key in REPORTS:
        d = requests.get(
            f"{BASE}/api/reports/v3/{key}",
            params={"page_size": 500},
            headers=admin_headers,
            timeout=120,
        ).json()
        assert d.get("cols"), (key, str(d)[:200])
        assert [c["key"] for c in d["cols"]][-3:] == ["total_deal_value", "total_agreement_value", "total_p5"], key
        rows = [r for r in d["rows"] if r.get("booking_id") == b["id"]]
        for r in rows:
            assert [r["total_deal_value"], r["total_agreement_value"], r["total_p5"]] == want, key
        assert d["totals"]["total_deal_value"] == sum(r["total_deal_value"] for r in d["rows"]) or d["count"] > 500
    bvc = requests.get(f"{BASE}/api/reports/v3/bills-vs-collection", headers=admin_headers, timeout=120).json()
    assert any(ln["key"] == "three_totals" and "Total P5 mode" in ln["text"] for ln in bvc["lines"])


def test_bookings_csv_and_home_period_carry_the_three_totals(admin_headers):
    r = requests.get(f"{BASE}/api/bookings", params={"format": "csv"}, headers=admin_headers, timeout=120)
    rows = list(csv.DictReader(io.StringIO(r.text)))
    assert rows and {"total_deal_value", "total_agreement_value", "total_p5"} <= set(rows[0])
    assert not any("cash" in h.lower() for h in rows[0])
    home = requests.get(f"{BASE}/api/home/bundle", headers=admin_headers, timeout=60).text
    assert '"three_totals":{"total_deal_value_paise"' in home.replace(" ", "")
