"""Phase 3J API: Flat cost master, price card, tamper / zero-account refusals, booking snapshot, bills per share."""

import os
import sys
import uuid

import requests

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from tests.conftest import BASE, TEST_PASSWORD, session_token  # noqa: E402
from tests.flat_claims import claim_flat  # noqa: E402

API = f"{BASE}/api"


def _get(h, p):
    r = requests.get(f"{API}{p}", headers=h, timeout=30)
    assert r.status_code == 200, r.text
    return r.json()


def _flat(h):
    ps = _get(h, "/projects?page_size=50")["items"]
    for p in ps:
        items = _get(h, f"/flats?project_id={p['id']}&status=Available&page_size=200")["items"]
        try:
            return claim_flat(items, ok=lambda f: (f.get("saleable_sqft") or 0) > 0 and not f.get("booking_id"))
        except StopIteration:
            continue
    raise AssertionError("no available flat with a saleable area")


def _cts(h):
    return {c["code"]: c["id"] for c in _get(h, "/master/charge-types?page_size=100")["items"]}


def _owner_cost(h):
    ct = _cts(h)
    return {
        "flat": {"mode": "per_sqft", "rate": 4500},
        "parking": {"mode": "fixed", "amount": 300000},
        "maintenance": {"mode": "per_sqft", "rate": 150},
        "others": [
            {"charge_type_id": ct["CLUB"], "mode": "per_sqft", "rate": 50},
            {"charge_type_id": ct["LEGAL"], "mode": "fixed", "amount": 25000},
        ],
    }


def _costed(h):
    f = _flat(h)
    r = requests.put(f"{API}/flat-cost/{f['id']}", json=_owner_cost(h), headers=h, timeout=30)
    assert r.status_code == 200, r.text
    return f, r.json()


def _price(f, area, p5, **kw):
    return {
        "discount_mode": "per_sqft",
        "discount_rate": 100,
        "p5": p5,
        "locked": {
            "flat_value": round(4500 * area),
            "parking": 300000,
            "maintenance": round(150 * area),
            "others_total": round(50 * area) + 25000,
        },
        **kw,
    }


def test_flat_cost_save_ready_and_sales_read_only(admin_headers):
    f, c = _costed(admin_headers)
    a = f["saleable_sqft"]
    assert c["ready"] and c["totals"]["flat"] == round(4500 * a) and c["totals"]["parking"] == 300000
    assert c["totals"]["maintenance"] == round(150 * a) and c["totals"]["others_total"] == round(50 * a) + 25000
    sales = {"Authorization": f"Bearer {session_token('sales@kkt.in', TEST_PASSWORD)}"}
    assert requests.get(f"{API}/flat-cost/{f['id']}", headers=sales, timeout=30).status_code == 200
    r = requests.put(f"{API}/flat-cost/{f['id']}", json=_owner_cost(admin_headers), headers=sales, timeout=30)
    assert r.status_code == 403


def test_price_card_tamper_and_zero_account_refused(admin_headers):
    h = admin_headers
    f, c = _costed(h)
    a = f["saleable_sqft"]
    fp = c["totals"]["total"] - round(100 * a)
    pv = requests.post(f"{API}/flat-cost/{f['id']}/price", json=_price(f, a, 1400000), headers=h, timeout=30).json()
    assert pv["total_before_gst"] == fp and pv["account"] == fp - 1400000
    assert pv["total_deal_value"] == pv["total_p5"] + pv["total_agreement_value"]
    bad = _price(f, a, 1400000)
    bad["locked"]["flat_value"] -= 1
    base = {
        "flat_id": f["id"],
        "customer_id": _get(h, "/customers?page_size=1")["items"][0]["id"],
        "booking_date": "2026-01-15",
    }
    hk = {**h, "Idempotency-Key": str(uuid.uuid4())}
    r = requests.post(f"{API}/bookings", json={**base, "price": bad}, headers=hk, timeout=30)
    assert r.status_code == 409 and r.json()["code"] == "PRICE_CHANGED"
    r = requests.post(
        f"{API}/bookings",
        json={**base, "price": _price(f, a, fp)},
        headers={**h, "Idempotency-Key": str(uuid.uuid4())},
        timeout=30,
    )
    assert r.status_code == 422 and r.json()["code"] == "ACCOUNT_ZERO"
    r = requests.post(
        f"{API}/bookings",
        json={**base, "agreement_value": fp, "cash_agreed": 0, "account_agreed": fp},
        headers={**h, "Idempotency-Key": str(uuid.uuid4()), "X-Raw-Body": "1"},
        timeout=30,
    )
    assert r.status_code == 422 and r.json()["code"] == "PRICE_REQUIRED"
    assert _get(h, f"/flats/{f['id']}")["status"] == "Available"


def test_booking_stores_snapshot_and_bills_per_share(admin_headers):
    h = admin_headers
    f, c = _costed(h)
    a = f["saleable_sqft"]
    cust = _get(h, "/customers?page_size=1")["items"][0]
    body = {
        "flat_id": f["id"],
        "customer_id": cust["id"],
        "booking_date": "2026-01-15",
        "discount_reason": "Festival offer",
        "price": _price(f, a, 1400000),
    }
    r = requests.post(f"{API}/bookings", json=body, headers={**h, "Idempotency-Key": str(uuid.uuid4())}, timeout=30)
    assert r.status_code in (200, 201), r.text
    bk = _get(h, f"/bookings/{r.json()['id']}")
    p = bk["pricing"]["price"]
    assert bk["pricing"]["model"] == "3j-v2"
    assert bk["agreement_value_paise"] == p["total_before_gst"] * 100
    assert bk["cash_agreed_paise"] == 1400000 * 100 and bk["account_agreed_paise"] == p["account"] * 100
    assert [x["code"] for x in bk["other_charges"]] == ["AGR_GST"]  # parking / maintenance / others inside the split
    assert bk["other_charges"][0]["total_paise"] == p["total_gst"] * 100
    assert bk["pricing"]["total_final_value_paise"] == p["total_deal_value"] * 100
    t = bk["three_totals"]
    assert t["total_deal_value_paise"] == p["total_deal_value"] * 100 and t["total_p5_paise"] == 1400000 * 100
    s = bk["summary"]
    pct = bk.get("raised_percent") or 0
    if pct:  # an on-booking instalment was raised: per share, GST in proportion
        assert s["cash_order_raised_paise"] == round(1400000 * pct / 100) * 100
        assert s["account_order_raised_paise"] == round(p["account"] * pct / 100) * 100
    r = requests.put(f"{API}/flat-cost/{f['id']}", json=_owner_cost(h), headers=h, timeout=30)
    assert r.status_code == 409 and "agreement revision" in r.json()["detail"]
    m = requests.post(
        f"{API}/flat-cost/apply-many",
        json={"flat_ids": [f["id"]], "cost": _owner_cost(h), "confirm": False},
        headers=h,
        timeout=30,
    ).json()
    assert m["skipped_note"] == "1 booked flat skipped" and m["count"] == 0
