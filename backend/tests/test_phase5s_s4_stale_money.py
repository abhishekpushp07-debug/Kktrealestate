"""5S S4 stale-money test: right after a receipt, every money surface shows it (0 s stale), while the Masters bundle
stays the same cached object (its stamp did not move). A1-e: FIN-1…5 too — the receipt's booking row is recomputed and
the other bookings' rows are reused."""

import uuid
from datetime import date

import requests

from tests.conftest import BASE
from tests.test_agreement_3a import _get, _p5_first_booking
from tests.test_phase3j_iter21 import _modes
from tests.test_phase_a1a_powerful import _db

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


def _fin(h, code, by=None):
    url = f"{BASE}/api/powerful/fin/{code}" + ("/drill" if by else "")
    body = {"filters": {}} | ({"by": by[0], "id": by[1]} if by else {})
    r = requests.post(url, json=body, headers=h, timeout=120)
    assert r.status_code == 200, r.text[:300]
    return r


def _fin_of(h, bid):
    """Booking `bid`'s own figures in FIN-1 (received), FIN-3 (open bills) and FIN-5 (billed, unpaid)."""
    mine = lambda r: [x for x in r.json()["rows"] if x.get("booking_id") == bid]
    return {
        "fin1 received": sum(x["received"] for x in mine(_fin(h, "FIN-1", ("all", None)))),
        "fin3 due": sum(x["open"] for x in mine(_fin(h, "FIN-3", ("all", None)))),
        "fin5 billed": sum(x["amount"] for x in mine(_fin(h, "FIN-5", ("kind", "Billed")))),
    }


def _masters_version():
    """The Masters ETag is a pure function of (data epoch, catalogues_version) — see catalogue_stamp."""
    db = _db()
    v = (db.settings.find_one({"key": "catalogues_version"}) or {}).get("value", 0)
    return v, [d.get("epoch") for d in db.cache_stamps.find({}, {"epoch": 1}).sort("_id")]


def test_receipt_is_on_every_money_surface_at_once(admin_headers, base_url, role_lock):
    h = admin_headers
    b = _p5_first_booking(h)
    for code in ("FIN-1", "FIN-2", "FIN-3", "FIN-4", "FIN-5"):
        _fin(h, code)  # warm: every booking's row is cached before the receipt
    fin0 = _fin_of(h, b["id"])
    before = _surfaces(h, b)
    for attempt in range(6):  # isolation: retry until no parallel test wrote during our window
        cat0 = requests.get(f"{base_url}/api/catalogues", headers=h, timeout=60)
        v0 = _masters_version()
        r = requests.post(
            f"{base_url}/api/payments",
            json={"booking_id": b["id"], "amount": AMT, "payment_date": date.today().isoformat(),
                  "payment_mode_id": _modes(h)["CASH"], "allocation": "auto", "remarks": "5S stale-money"},
            headers={**h, "Idempotency-Key": uuid.uuid4().hex},
            timeout=90,
        )  # fmt: skip
        assert r.status_code in (200, 201), r.text[:300]
        cat1 = requests.get(f"{base_url}/api/catalogues", headers={**h, "If-None-Match": cat0.headers["etag"]})
        v1 = _masters_version()
        if attempt == 0:
            rid, after, fin1 = (
                r.json()["id"],
                _surfaces(h, b),
                _fin_of(h, b["id"]),
            )  # no wait at all: the next read must already be right
            rows = [_fin(h, c).headers["X-Fin-Rows"] for c in ("FIN-1", "FIN-3", "FIN-5")]
        if v0 == v1:  # isolation: no parallel test moved Masters in our window, so the ETag must hold
            assert cat1.status_code == 304  # Masters unchanged by the receipt
            break
    else:  # a receipt that bumped Masters itself would land here every time
        raise AssertionError("Masters moved in each of 6 receipt windows")
    p = AMT * 100
    assert after["booking received"] - before["booking received"] == p
    assert after["bundle received"] - before["bundle received"] == p
    assert after["ledger rows"] > before["ledger rows"]  # the receipt is on the booking ledger
    assert before["tile due"] - after["tile due"] == min(p, before["tile due"])
    assert after["home cash today"] - before["home cash today"] >= p  # company-wide; other tests may add more
    assert fin1["fin1 received"] - fin0["fin1 received"] == p
    assert fin0["fin3 due"] - fin1["fin3 due"] == min(p, fin0["fin3 due"])
    assert fin0["fin5 billed"] - fin1["fin5 billed"] == min(p, fin0["fin5 billed"])
    day = _fin(h, "FIN-2", ("all", None)).json()["rows"]
    assert rid in {x.get("id") for x in day}  # today's day book has the receipt
    for x in rows:  # only the touched booking (plus whatever parallel tests wrote) is recomputed; the rest reused
        done, read = map(int, x.split("/"))
        assert read == 0 or done <= max(5, read // 10), rows
