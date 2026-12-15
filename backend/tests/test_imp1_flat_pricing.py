"""Phase IMP1: the flat-pricing import confirm reads what its preview stores (`price_paise`; flats keep `price_paise`, the
rupee `price` is the legacy field backfill_price_paise retired) and writes the same flat price as a manual price entry."""

import io

import requests

from tests.conftest import BASE
from tests.flat_claims import own_flats

API = f"{BASE}/api"
RUPEES = 6543210.5


def _get(h, fid):
    r = requests.get(f"{API}/flats/{fid}", headers=h, timeout=30)
    assert r.status_code == 200, r.text[:300]
    return r.json()


def test_preview_then_confirm_writes_the_manual_entry_price(admin_headers):
    fa, fb = own_flats(API, admin_headers, 2)
    csv = f"flat_number,price,rate_per_sqft\n{fa['flat_number']},{RUPEES},\n"
    prev = requests.post(
        f"{API}/imports/flat-pricing/preview",
        headers=admin_headers,
        params={"project_id": fa["project_id"]},
        files={"file": ("pricing.csv", io.BytesIO(csv.encode()), "text/csv")},
        timeout=30,
    )
    assert prev.status_code == 200, prev.text[:300]
    p = prev.json()
    assert p["confirm_token"] and p["rows"][0]["data"]["price_paise"] == round(RUPEES * 100), p
    conf = requests.post(
        f"{API}/imports/flat-pricing/confirm",
        headers=admin_headers,
        params={"confirm_token": p["confirm_token"]},
        timeout=30,
    )
    assert conf.status_code in (200, 201), conf.text[:300]
    man = requests.patch(
        f"{API}/flats/{fb['id']}", headers=admin_headers, json={"price": RUPEES, "version": fb["version"]}, timeout=30
    )
    assert man.status_code == 200, man.text[:300]
    a, b = _get(admin_headers, fa["id"]), _get(admin_headers, fb["id"])
    assert a["price_paise"] == b["price_paise"] == round(RUPEES * 100)
    assert [x["amount"] for x in a["price_breakup"]] == [x["amount"] for x in b["price_breakup"]] == [RUPEES]
    assert a["version"] == fa["version"] + 1
