"""Phase IMP2 (REQ-1580/1581): a flat priced by the CSV import behaves like one priced by hand — the same price source,
breakup and kept rate-card price after the import, after a later manual change and after re-entering the first price.
The lab (tools/lab/imp2_lab.py) proves Q-1530 on twin live-like copies."""

import io

import requests

from tests.conftest import BASE
from tests.flat_claims import own_flats

API = f"{BASE}/api"
KEYS = ("price_paise", "price_source", "price_breakup", "rate_card_breakup", "rate_card_price_paise", "rate_per_sqft",
        "rate_card_id")  # fmt: skip


def _flat(h, fid):
    r = requests.get(f"{API}/flats/{fid}/pricing", headers=h, timeout=30)
    assert r.status_code == 200, r.text[:300]
    return {k: r.json().get(k) for k in KEYS}


def _manual(h, fid, rupees):
    v = requests.get(f"{API}/flats/{fid}", headers=h, timeout=30).json()["version"]
    r = requests.patch(f"{API}/flats/{fid}", headers=h, json={"price": rupees, "version": v}, timeout=30)
    assert r.status_code == 200, r.text[:300]


def _import(h, f, rupees):
    csv = f"flat_number,price,rate_per_sqft\n{f['flat_number']},{rupees},\n"
    p = requests.post(f"{API}/imports/flat-pricing/preview", headers=h, params={"project_id": f["project_id"]},
                      files={"file": ("p.csv", io.BytesIO(csv.encode()), "text/csv")}, timeout=30).json()  # fmt: skip
    r = requests.post(f"{API}/imports/flat-pricing/confirm", headers=h, params={"confirm_token": p["confirm_token"]},
                      timeout=30)  # fmt: skip
    assert r.status_code == 200, r.text[:300]


def test_import_first_equals_manual_first_at_every_step(admin_headers):
    fi, fm = own_flats(API, admin_headers, 2)
    assert _flat(admin_headers, fi["id"]) == _flat(admin_headers, fm["id"])  # twins to begin with
    p1, p2 = 4_321_098.75, 4_400_000.0
    _import(admin_headers, fi, p1)
    _manual(admin_headers, fm["id"], p1)
    for step in ("first price", "manual change", "first price again"):
        a, b = _flat(admin_headers, fi["id"]), _flat(admin_headers, fm["id"])
        assert a == b, (step, a, b)
        if step == "first price":
            assert a["price_paise"] == round(p1 * 100) and a["price_source"] == "manual"
            _manual(admin_headers, fi["id"], p2)
            _manual(admin_headers, fm["id"], p2)
        elif step == "manual change":
            _manual(admin_headers, fi["id"], p1)
            _manual(admin_headers, fm["id"], p1)
