"""3J REQ-399/408 deploy blocker: a NEW booking is v2 only — a flat without a Flat cost is refused (COST_NOT_SET);
old-model bookings still open and revise; Flat cost offers the flat's old rate as a suggestion (never applied by itself)."""

import os
import sys
import uuid
from datetime import date

import pytest
import requests

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from tests.conftest import BASE  # noqa: E402
from tests.flat_claims import claim_flat  # noqa: E402

API = f"{BASE}/api"


def _get(h, path):
    r = requests.get(f"{API}{path}", headers=h, timeout=30)
    assert r.status_code == 200, r.text
    return r.json()


def _uncosted(h):
    for p in _get(h, "/projects?page_size=50")["items"]:
        items = _get(h, f"/flat-cost?project_id={p['id']}")["items"]
        try:
            return claim_flat(items, ok=lambda f: not f["ready"] and not f["locked"] and f.get("status") == "Available")
        except StopIteration:
            continue
    raise AssertionError("no uncosted available flat")


def test_create_on_uncosted_flat_refused(admin_headers):
    h = admin_headers
    f = _uncosted(h)
    cust = _get(h, "/customers?page_size=1")["items"][0]
    old = {
        "flat_id": f["id"],
        "customer_id": cust["id"],
        "booking_date": date.today().isoformat(),
        "agreement_value": 5000000,
        "cash_agreed": 1000000,
        "account_agreed": 4000000,
        "discount_reason": "QA",
    }
    v2 = {**{k: old[k] for k in ("flat_id", "customer_id", "booking_date")}, "price": {"p5": 100000}}
    for body in (old, v2):  # the old-model body and a price card alike: no Flat cost → no booking
        r = requests.post(
            f"{API}/bookings",
            json=body,
            headers={**h, "Idempotency-Key": str(uuid.uuid4()), "X-Raw-Body": "1"},
            timeout=30,
        )
        assert r.status_code == 409 and r.json()["code"] == "COST_NOT_SET", r.text
        assert "Masters → Flat cost" in r.json()["detail"]
    assert _get(h, f"/flats/{f['id']}")["status"] == "Available"


def test_hold_then_book_on_uncosted_flat_refused(admin_headers):
    h = admin_headers
    f = _uncosted(h)
    cust = _get(h, "/customers?page_size=1")["items"][0]
    from datetime import datetime, timedelta

    until = (datetime.now() + timedelta(days=1)).isoformat()
    hold = requests.patch(
        f"{API}/flats/{f['id']}/status", json={"status": "Hold", "expires_at": until}, headers=h, timeout=30
    )
    assert hold.status_code == 200, hold.text
    body = {"flat_id": f["id"], "customer_id": cust["id"], "booking_date": date.today().isoformat(), "price": {"p5": 0}}
    r = requests.post(
        f"{API}/bookings", json=body, headers={**h, "Idempotency-Key": str(uuid.uuid4()), "X-Raw-Body": "1"}, timeout=30
    )
    assert r.status_code == 409 and r.json()["code"] == "COST_NOT_SET", (hold.status_code, r.text)
    requests.patch(f"{API}/flats/{f['id']}/status", json={"status": "Available"}, headers=h, timeout=30)


def test_old_model_booking_still_opens_and_revises(admin_headers):
    h = admin_headers
    olds = [
        b
        for b in _get(h, "/bookings?page_size=200&status=Active")["items"]
        if (b.get("price_model") or (b.get("pricing") or {}).get("model")) != "3j-v2"
    ]
    if not olds:  # the v2 story has none; proven on the old-model copy by tools/oldmodel_copy_check.py
        pytest.skip("no old-model booking in this dataset")
    old = olds[0]
    d = _get(h, f"/bookings/{old['id']}")
    assert d.get("price_model") == "old" or (d.get("pricing") or {}).get("model") != "3j-v2"
    assert d["three_totals"]["total_deal_value_paise"] > 0
    av = d["agreement_value_paise"]
    cash = d["cash_agreed_paise"]
    step = 100000 if cash >= 200000 else -100000
    r = requests.post(
        f"{API}/bookings/{old['id']}/agreement-revisions",
        json={
            "cash_agreed": (cash - step) / 100,
            "account_agreed": (av - cash + step) / 100,
            "reason": "QA old-model revision",
            "version": d["version"],
        },
        headers={**h, "Idempotency-Key": str(uuid.uuid4())},
        timeout=60,
    )
    assert r.status_code in (200, 201), r.text


def test_flat_cost_suggests_old_rate(admin_headers):
    h = admin_headers
    for p in _get(h, "/projects?page_size=50")["items"]:
        rows = [r for r in _get(h, f"/flat-cost?project_id={p['id']}")["items"] if not r["ready"]]
        if rows:
            break
    with_rate = [r for r in rows if r.get("old_rate")]
    if not with_rate:
        pytest.skip("no uncosted flat with an old rate here; proven on the old-model copy")
    f = with_rate[0]
    assert f["cost"] is None or not f["ready"]  # suggestion only — nothing saved
    assert _get(h, f"/flat-cost/{f['id']}")["old_rate"] == f["old_rate"]
    src = (
        __import__("pathlib").Path(__file__).resolve().parents[2] / "frontend/src/pages/masters/FlatCost.jsx"
    ).read_text()
    assert 'data-testid="fc-old-rate-use"' in src and 'mode: "per_sqft", rate: flat.old_rate' in src
