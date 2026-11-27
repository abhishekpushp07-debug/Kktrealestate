"""5S S2: one-call screens return exactly what the separate calls returned (booking page, Home strips, compact list)."""

import json

import pytest
import requests

API = None


@pytest.fixture(autouse=True)
def _api(base_url):
    global API
    API = f"{base_url}/api"


def _get(h, path, **kw):
    r = requests.get(f"{API}{path}", headers=h, timeout=120, **kw)
    assert r.status_code == 200, (path, r.status_code, r.text[:300])
    return r.json()


def _some_booking(h):
    return _get(h, "/bookings?page_size=5&status=Active")["items"][0]["id"]


def test_booking_bundle_equals_the_three_calls(admin_headers):
    h = admin_headers
    bid = _some_booking(h)
    one = _get(h, f"/bookings/{bid}/bundle")
    assert one["booking"] == _get(h, f"/bookings/{bid}")
    assert one["ledger"] == _get(h, f"/bookings/{bid}/ledger")
    assert one["actions"] == _get(h, f"/bookings/{bid}/actions")
    assert one["plan_timeline"] == _get(h, f"/bookings/{bid}/plan-timeline")
    assert one["agreement"] == _get(h, f"/bookings/{bid}/agreement")


def test_home_bundle_extras_equal_their_endpoints(admin_headers):
    h = admin_headers
    ex = _get(h, "/home/bundle?period=month")["extras"]
    desk = _get(h, "/bookings/agreement-desk/list")
    small = _get(h, "/bookings/agreement-desk/list?counts_only=true")
    assert small == {"counts": desk["counts"], "account_beyond_cap_count": desk["account_beyond_cap_count"]}
    from services.money import present_money  # the bundle adds rupee twins to every *_paise key, as all of Home

    assert ex["loan_reminders"] == present_money(_get(h, "/project-loans/reminders/home"))
    assert ex["pinned_views"] == _get(h, "/reports/presets")


def test_compact_booking_rows_are_a_subset_and_small(admin_headers):
    h = admin_headers
    for _ in range(5):  # a parallel test may add a booking between the reads: compare reads of the same data
        full = _get(h, "/bookings?page_size=50&status=Active")
        r = requests.get(f"{API}/bookings?page_size=50&status=Active&view=compact", headers=h, timeout=120)
        small = r.json()
        again = _get(h, "/bookings?page_size=50&status=Active")
        if (again["total"], again["status_counts"]) == (full["total"], full["status_counts"]):
            break
    per50 = len(json.dumps(small["items"]).encode()) * 50 / max(1, len(small["items"]))
    assert per50 <= 60_000, per50  # REQ-668: ≤ 60 KB per 50 rows (measured before the comparison below rebuilds rows)
    assert [i["id"] for i in small["items"]] == [i["id"] for i in full["items"]]
    assert small["status_counts"] == full["status_counts"] and small["total"] == full["total"]
    for a, b in zip(small["items"], full["items"]):
        if (a.get("card") or {}).get("plan"):  # the plan bar's [seq, name, percent, status] rows are the full segments
            segs = a["card"]["plan"].pop("segs")
            assert segs == [[x["seq"], x["name"], x["percent"], x["status"]] for x in b["card"]["plan"]["segments"]]
            a["card"]["plan"]["segments"] = b["card"]["plan"]["segments"]
        for k, v in a.items():
            if isinstance(v, dict):
                assert v == {x: b[k][x] for x in v}, k
            else:
                assert v == b[k], k
