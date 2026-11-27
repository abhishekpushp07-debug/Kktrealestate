"""5S S4 stale-money test: right after a receipt, every money surface shows it (0 s stale), while the Masters bundle
stays the same cached object (its stamp did not move)."""

import uuid
from datetime import date

import requests

from tests.test_agreement_3a import _get, _p5_first_booking
from tests.test_phase3j_iter21 import _modes

AMT = 25_000  # ₹


def _surfaces(h, b):
    bk = _get(h, f"/bookings/{b['id']}")
    one = _get(h, f"/bookings/{b['id']}/bundle")
    lst = [i for i in _get(h, f"/bookings?project_id={bk['project_id']}&page_size=200&view=compact")["items"]]
    tile = next(i for i in lst if i["id"] == b["id"])
    led = one["ledger"]["rows"]
    return {
        "booking received": bk["summary"]["total_received_paise"],
        "bundle received": one["booking"]["summary"]["total_received_paise"],
        "ledger rows": len(led),
        "tile due": tile["card"]["balance"]["due_paise"],
        "home cash today": _get(h, "/home/bundle?period=month")["widgets"]["money_today"]["data"]["cash"][
            "amount_paise"
        ],
    }


def test_receipt_is_on_every_money_surface_at_once(admin_headers, base_url, role_lock):
    h = admin_headers
    b = _p5_first_booking(h)
    cat0 = requests.get(f"{base_url}/api/catalogues", headers=h, timeout=60)
    before = _surfaces(h, b)
    r = requests.post(
        f"{base_url}/api/payments",
        json={"booking_id": b["id"], "amount": AMT, "payment_date": date.today().isoformat(),
              "payment_mode_id": _modes(h)["CASH"], "allocation": "auto", "remarks": "5S stale-money"},
        headers={**h, "Idempotency-Key": uuid.uuid4().hex},
        timeout=90,
    )  # fmt: skip
    assert r.status_code in (200, 201), r.text[:300]
    after = _surfaces(h, b)  # no wait at all: the next read must already be right
    p = AMT * 100
    assert after["booking received"] - before["booking received"] == p
    assert after["bundle received"] - before["bundle received"] == p
    assert after["ledger rows"] > before["ledger rows"]  # the receipt is on the booking ledger
    assert before["tile due"] - after["tile due"] == min(p, before["tile due"])
    assert after["home cash today"] - before["home cash today"] >= p  # company-wide; other tests may add more
    cat1 = requests.get(f"{base_url}/api/catalogues", headers={**h, "If-None-Match": cat0.headers["etag"]})
    assert cat1.status_code == 304  # Masters unchanged by the receipt
