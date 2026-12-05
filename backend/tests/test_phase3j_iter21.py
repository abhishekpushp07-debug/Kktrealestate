"""3J tester iteration 21: P5 receipts settle only P5 bills; no pre-GST "agreement"; price list v2; Start fresh UI; GST preset."""

import os
import pathlib
import re
import sys
import uuid
from datetime import date

import requests

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from tests.conftest import BASE, TEST_PASSWORD, session_token  # noqa: E402
from tests.test_phase3j_api import _costed, _get, _owner_cost, _price  # noqa: E402

API = f"{BASE}/api"
FE = pathlib.Path(__file__).resolve().parents[2] / "frontend" / "src"
PRE_GST_AGREEMENT = re.compile(r"(?<!Total )\bAgreement value\b")


def _book_with_bill(h):
    """A v2 booking with an on-booking bill raised on both shares (P5 + Account + its GST line)."""
    f, _ = _costed(h)
    plans = _get(h, f"/projects/{f['project_id']}/blocks/{f['block_id']}/payment-plans")["items"]
    cust = _get(h, "/customers?page_size=1")["items"][0]
    body = {
        "flat_id": f["id"],
        "customer_id": cust["id"],
        "booking_date": date.today().isoformat(),
        "discount_reason": "Festival offer",
        "price": _price(f, f["saleable_sqft"], 1400000),
        "payment_plan_id": plans[0]["id"] if plans else None,
        "remarks": "3j-iter21",
    }
    r = requests.post(f"{API}/bookings", json=body, headers={**h, "Idempotency-Key": str(uuid.uuid4())}, timeout=60)
    assert r.status_code in (200, 201), r.text
    return _get(h, f"/bookings/{r.json()['id']}")


def _modes(h):
    return {m["code"]: m["id"] for m in _get(h, "/master/payment-modes")["items"]}


def _pay(h, bk, mode_id, amount, **kw):
    body = {
        "booking_id": bk["id"],
        "amount": amount,
        "payment_date": date.today().isoformat(),
        "payment_mode_id": mode_id,
        "remarks": "3j-iter21",
        **kw,
    }
    return requests.post(f"{API}/payments", json=body, headers={**h, "Idempotency-Key": str(uuid.uuid4())}, timeout=60)


def test_p5_receipt_auto_settles_only_p5_bills(admin_headers):
    h = admin_headers
    bk = _book_with_bill(h)
    r = _pay(h, bk, _modes(h)["CASH"], 200000, allocation="auto")
    assert r.status_code in (200, 201), r.text
    allocs = r.json()["allocations"]
    assert allocs and all(a["kind"] != "OTHER_CHARGE" and a["category"] == "Cash" for a in allocs), allocs
    s = _get(h, f"/bookings/{bk['id']}")["summary"]
    assert s["cash_paid_paise"] == 200000 * 100 and (s.get("other_charges_paid_paise") or 0) == 0
    prev = requests.post(
        f"{API}/payments/allocation-preview",
        json={"booking_id": bk["id"], "amount": 10_00_000, "payment_mode_id": _modes(h)["CASH"]},
        headers=h,
        timeout=30,
    ).json()
    assert all(a["kind"] in ("FLAT_VALUE", "ADVANCE") and a["category"] == "Cash" for a in prev["allocations"])


def test_p5_receipt_manual_refused_on_account_or_gst(admin_headers):
    h = admin_headers
    bk = _book_with_bill(h)
    cash = _modes(h)["CASH"]
    gst = next(ln for ln in bk["other_charges"] if ln["code"] == "AGR_GST")
    r = _pay(h, bk, cash, 1000, against="OTHER_CHARGE", other_charge_line_id=gst["line_id"])
    assert r.status_code == 422 and r.json()["code"] == "P5_NOT_FOR_ACCOUNT", r.text
    r = _pay(h, bk, cash, 1000, against="FLAT_VALUE", payment_category="Account")
    assert r.status_code == 422 and r.json()["code"] == "SHARE_MISMATCH", r.text
    r = _pay(h, bk, cash, 1000, against="FLAT_VALUE")  # no category sent: the method decides (P5 share)
    assert r.status_code in (200, 201) and r.json()["payment_category"] == "Cash", r.text


def test_bank_receipt_settles_account_and_gst(admin_headers):
    h = admin_headers
    bk = _book_with_bill(h)
    bank = _get(h, "/master/bank-accounts?page_size=10")["items"][0]
    r = _pay(
        h,
        bk,
        _modes(h)["NEFT_RTGS"],
        5000,
        allocation="auto",
        bank_account_id=bank["id"],
        instrument={"number": f"UTR{uuid.uuid4().hex[:8]}"},
    )
    assert r.status_code in (200, 201), r.text
    assert all(a["category"] == "Account" for a in r.json()["allocations"])


def test_no_pre_gst_total_labelled_agreement(admin_headers):
    for key in ("booking-register", "customer-status", "sales-summary", "realised-rate"):
        r = requests.get(f"{API}/reports/v3/{key}", headers=admin_headers, timeout=60)
        if r.status_code == 404:
            continue
        labels = [c["label"] for c in r.json()["meta"]["columns"]]
        assert not [x for x in labels if PRE_GST_AGREEMENT.search(x)], (key, labels)
        assert "Total (before GST)" in labels or key not in ("booking-register", "customer-status"), (key, labels)
    shown = re.compile(r'label="Agreement"|k="Agreement"|>\s*Agreement value\s*<|"Agreement value"|Agreement <Money')
    bad = [
        str(p.relative_to(FE))
        for p in FE.rglob("*.jsx")
        if shown.search(p.read_text()) and p.name not in ("PricingSetupTab.jsx",)
    ]
    assert not bad, bad


def test_price_list_is_v2_with_cost_not_set(admin_headers):
    d = _get(admin_headers, "/reports/v3/price-list")
    labels = [c["label"] for c in d["meta"]["columns"]]
    for want in ("Flat value", "Parking", "Maintenance", "Other costs", "Total (before GST)"):
        assert want in labels, labels
    assert any(ln["text"].startswith("Cost not set: ") for ln in d["lines"]), d["lines"]
    assert "Cost not set:" in d["formula"]


def test_start_fresh_has_super_admin_ui():
    adv = (FE / "pages/admin/AdminAdvanced.jsx").read_text()
    assert 'user?.role_name === "Super Admin" && <StartFresh />' in adv
    sf = (FE / "components/admin/StartFresh.jsx").read_text()
    assert "typed === d.confirm_text" in sf and 'data-testid="start-fresh-backup-note"' in sf
    accounts = {"Authorization": f"Bearer {session_token('accounts@kkt.in', TEST_PASSWORD)}"}
    assert requests.get(f"{API}/admin/start-fresh", headers=accounts, timeout=30).status_code == 403


def test_masters_gst_preset_on_carries_18_percent(admin_headers):
    h = admin_headers
    f, _ = _costed(h)
    cost = _owner_cost(h)
    cost["maintenance"] = {**cost["maintenance"], "gst_on": True}
    r = requests.put(f"{API}/flat-cost/{f['id']}", json=cost, headers=h, timeout=30)
    assert r.status_code == 200, r.text
    body = _price(f, f["saleable_sqft"], 1400000)
    p = requests.post(f"{API}/flat-cost/{f['id']}/price", json=body, headers=h, timeout=30)
    assert p.status_code == 200, p.text
    g = p.json()["gst_maintenance"]
    assert g["on"] and g["percent"] == 18 and g["amount"] > 0
