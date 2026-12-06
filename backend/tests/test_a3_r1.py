"""Phase A3-r1: the Building-view flat card (REQ-834) and Hold-for-this-customer beyond the first page."""

import requests

from tests.conftest import BASE
from tests.flat_claims import own_flats
from tests.test_a3_status import _book, _post, _st

API = f"{BASE}/api"


def _card(h, fid):
    r = requests.get(f"{API}/inventory/flat-card/{fid}", headers=h, timeout=30)
    assert r.status_code == 200, r.text
    return r.json()


def _far_customer(h):
    r = requests.get(f"{API}/customers", headers=h, params={"page_size": 50, "page": 2}, timeout=30).json()
    items = (
        r["items"] or requests.get(f"{API}/customers", headers=h, params={"page_size": 50}, timeout=30).json()["items"]
    )
    return items[-1]


def test_card_available_held_with_far_customer_and_booked(admin_headers):
    f = own_flats(API, admin_headers, 3)
    c = _card(admin_headers, f[0]["id"])
    assert c["status"] == "Available" and c["flat_number"] == f[0]["flat_number"]
    assert c["tower"] and c["area"] and "is_corner" in c and c["price_paise"] is not None
    assert c["detail"] is None and c["booking"] is None
    cust = _far_customer(admin_headers)
    r = _post(admin_headers, "/inventory/status", {"flat_ids": [f[1]["id"]], "status": "Hold", "hold_days": 3,
                                                   "note": "A3-r1", "for_customer_id": cust["id"]})  # fmt: skip
    assert r.status_code == 200 and r.json()["summary"]["changed"] == 1, r.text
    assert _st([f[1]["id"]])[f[1]["id"]]["hold"]["for_customer_id"] == cust["id"]
    h = _card(admin_headers, f[1]["id"])
    assert h["status"] == "Hold" and h["detail"]["for"] == cust["full_name"]
    assert h["detail"]["by"] and h["detail"]["since"] and h["detail"]["expires"] and h["detail"]["reason"] == "A3-r1"
    assert _book(admin_headers, f[2], cust["id"]).status_code in (200, 201)
    b = _card(admin_headers, f[2]["id"])
    assert b["status"] == "Booked" and b["booking"]["booking_number"].startswith("BK-") and b["booking"]["id"]


def test_card_unknown_flat_404(admin_headers):
    r = requests.get(f"{API}/inventory/flat-card/nope", headers=admin_headers, timeout=30)
    assert r.status_code == 404
