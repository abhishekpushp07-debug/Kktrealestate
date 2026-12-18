"""Phase A2 P5 · REQ-813: CUS reports refresh at once after a write (document, KYC status, receipt) — no wait."""

import io
import uuid
from datetime import date

import pytest
import requests

from tests.conftest import BASE

API = f"{BASE}/api"
PNG = (b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89"
       b"\x00\x00\x00\rIDATx\x9cc\xf8\xff\xff?\x00\x05\xfe\x02\xfe\xa7V\xbd\xfa\x00\x00\x00\x00IEND\xaeB`\x82")  # fmt: skip


def _run(h, code):
    r = requests.post(f"{API}/powerful/cus/{code}", json={"filters": {}}, headers=h, timeout=120)
    assert r.status_code == 200, r.text
    return r.json()


@pytest.mark.load_sensitive  # writes money; run alone so readers elsewhere never see it mid-check
def test_document_and_kyc_changes_show_at_once(admin_headers):
    h = admin_headers
    row = next(x for x in _run(h, "CUS-4")["rows"] if "Booking Form" in x["missing"])
    from tests.test_phase_a1a_powerful import _db

    dt = _db().document_types.find_one({"name": "Booking Form", "is_active": True, "deleted_at": None})
    r = requests.post(f"{API}/documents", headers=h, timeout=60,
                      files={"file": ("tscheck-a2-fresh.png", io.BytesIO(PNG), "image/png")},
                      data={"entity_type": "booking", "entity_id": row["booking_id"], "document_type_id": dt["id"]})  # fmt: skip
    assert r.status_code == 201, r.text
    try:
        now = next(x for x in _run(h, "CUS-4")["rows"] if x["booking_id"] == row["booking_id"])
        assert now["present"] == row["present"] + 1 and "Booking Form" not in now["missing"]
    finally:
        assert requests.delete(f"{API}/documents/{r.json()['id']}", headers=h, timeout=60).status_code in (200, 204)
    back = next(x for x in _run(h, "CUS-4")["rows"] if x["booking_id"] == row["booking_id"])
    assert back["present"] == row["present"]
    c = next(x for x in _run(h, "CUS-1")["customers"] if x["kyc"] == "Verified")
    k = requests.post(f"{API}/customers/{c['customer_id']}/kyc-status", json={"kyc_status": "Submitted"}, headers=h)
    assert k.status_code == 200, k.text
    try:
        assert (
            next(x for x in _run(h, "CUS-1")["customers"] if x["customer_id"] == c["customer_id"])["kyc"] == "Submitted"
        )
    finally:
        requests.post(f"{API}/customers/{c['customer_id']}/kyc-status", json={"kyc_status": "Verified"}, headers=h)
    assert next(x for x in _run(h, "CUS-1")["customers"] if x["customer_id"] == c["customer_id"])["kyc"] == "Verified"


@pytest.mark.load_sensitive  # writes money; run alone so readers elsewhere never see it mid-check
def test_receipt_moves_cus1_and_cus3_at_once(admin_headers, role_lock):
    h = admin_headers
    card = _run(h, "CUS-3")["cards"][0]
    c1 = next(x for x in _run(h, "CUS-1")["customers"] if x["customer_id"] == card["customer_id"])
    from tests.test_phase5s_s4_stale_money import _modes

    modes = _modes(h)
    mode = modes["CASH"]  # as the 5S stale-money test: a P5-mode receipt, seen by a full-access viewer
    r = requests.post(f"{API}/payments", headers={**h, "Idempotency-Key": uuid.uuid4().hex}, timeout=90,
                      json={"booking_id": card["booking_id"], "amount": 1000, "payment_date": date.today().isoformat(),
                            "payment_mode_id": mode, "allocation": "auto", "remarks": "A2 CUS freshness",
                            "instrument": {"number": f"A2F{uuid.uuid4().hex[:8]}"}})  # fmt: skip
    assert r.status_code in (200, 201), r.text[:300]
    a1 = next(x for x in _run(h, "CUS-1")["customers"] if x["customer_id"] == card["customer_id"])
    assert a1["received"] - c1["received"] == 100_000
    a3 = next(x for x in _run(h, "CUS-3")["cards"] if x["booking_id"] == card["booking_id"])
    assert card["due"] - a3["due"] == 100_000
