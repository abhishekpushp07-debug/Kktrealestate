"""MC4-c (REQ-1064…1068, Q-210): Include = Account + Cash for that booking (agreement figure, GST base, 10 % cap);
Ignore / closed / pop-up off = Account only; KKT never asked and never changed."""

import requests

from core import company_scope as cs
from services import billing_rule as BR
from services import cash_in_agreement as CIA
from services import price_model as PM
from services import wording as W
from tests.conftest import BASE, TEST_PASSWORD, session_token
from tests.test_mc2_company import _create, _h

API = f"{BASE}/api"
COST = {"flat": {"mode": "per_sqft", "rate": 4000}}


def _price(choice=None, p5=100000):
    return PM.compute(COST, 1000, {"discount_mode": "total", "discount_total": 0, "p5": p5,
                                   **({"cash_in_agreement": choice} if choice else {})})  # fmt: skip


def test_include_moves_agreement_value_gst_base_and_cap():
    ign, inc, kkt = _price("ignore"), _price("include"), _price()
    assert ign == kkt  # Ignore prices exactly like KKT today
    A, P = kkt["account"], kkt["p5"]
    assert inc["gst_account"]["amount"] == PM.gst_of(A + P, inc["gst_account"]["percent"])
    assert (
        inc["total_agreement_value"] == A + P + inc["total_gst"]
        and inc["total_deal_value"] == inc["total_agreement_value"]
    )
    assert kkt["total_agreement_value"] == A + kkt["total_gst"] and "cash_in_agreement" not in kkt
    b = {"account_agreed_paise": A * 100, "cash_agreed_paise": P * 100}
    assert BR.cap_base(b) == A * 100 and BR.cap_base(b | {"cash_in_agreement": "not_included"}) == A * 100
    assert BR.cap_base(b | {"cash_in_agreement": "included"}) == (A + P) * 100
    assert _price("include", p5=0) == _price(p5=0)  # no cash component: nothing to include


def test_choice_only_for_standard_english_default_ignore():
    keep, cs.HOME["id"] = cs.HOME["id"], cs.HOME["id"] or "home-co"
    W._CACHE["co-std"] = (1e18, W.STANDARD, "Acme")
    try:
        home = cs.HOME["id"]
        assert CIA.choice_for(home, "include") is None and CIA.stored(home, {"cash_in_agreement": "include"}) == {}
        assert CIA.choice_for("co-std", "include") == "include"
        assert CIA.choice_for("co-std", None) == "ignore"  # closed without a choice / pop-up off = Ignore
        assert CIA.stored("co-std", {"cash_in_agreement": "include"}) == {"cash_in_agreement": "included"}
        assert CIA.stored("co-std", {}) == {"cash_in_agreement": "not_included"}
    finally:
        W._CACHE.pop("co-std", None)
        cs.HOME["id"] = keep


def test_settings_bookings_popup_default_and_history():
    _, out = _create()
    h = _h(out["access_token"])
    assert requests.get(f"{API}/settings/bookings", headers=h).json() == {"applies": True, "cash_popup": True}
    assert requests.put(f"{API}/settings/bookings", json={"cash_popup": False}, headers=h).json()["cash_popup"] is False
    assert requests.get(f"{API}/settings/bookings", headers=h).json()["cash_popup"] is False
    rows = requests.get(f"{API}/history", headers=h, params={"limit": 20}).json()
    assert any("Ignore made the default" in (r.get("action") or "") for r in rows.get("items", [])), rows
    kkt = _h(session_token("admin@kkt.in", TEST_PASSWORD))
    assert requests.get(f"{API}/settings/bookings", headers=kkt).json() == {"applies": False}
    assert requests.put(f"{API}/settings/bookings", json={"cash_popup": False}, headers=kkt).status_code == 404


def test_cash_edit_include_follows_account_plus_current_cash():
    from routers.bookings import _revised_price

    inc, kkt = _price("include", p5=300000), _price(p5=300000)
    A, P = kkt["account"], kkt["p5"]
    moved = 123457
    r_inc = _revised_price(inc, (P + moved) * 100, (A - moved) * 100)
    r_kkt = _revised_price(kkt, (P + moved) * 100, (A - moved) * 100)
    assert r_inc["agreement_base"] == A + P and r_inc["cash_in_agreement"] == "include"  # Account + current Cash
    assert r_inc["gst_account"]["amount"] == PM.gst_of(A + P, inc["gst_account"]["percent"])
    assert "agreement_base" not in r_kkt and r_kkt["total_agreement_value"] == A - moved + r_kkt["total_gst"]
    assert r_kkt == _revised_price(kkt, (P + moved) * 100, (A - moved) * 100)  # KKT path unchanged by MC4
