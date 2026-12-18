"""JRN-583..586: Include puts cash in agreement value / GST base; Ignore keeps Account; Settings → Bookings switch."""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _mc4 import company, setup, book  # noqa: E402


def test_include_agreement_45l_gst_and_history():
    c, a = company()
    plan, proj, custs = setup(a, c["cid"])
    b = book(a, plan, proj, custs[2], choice="include")
    assert b["cash_in_agreement"] == "included"
    assert b["agreement_value"] == 4500000 and b["pricing"]["agreement_gst"] == 45000, b["pricing"]
    assert b["pricing"]["price"]["agreement_base"] == 4500000 and b["pricing"]["price"]["total_agreement_value"] == 4545000
    h = a.call("GET", "/history/record", entity_type="booking", entity_id=b["id"])
    assert any(r["action"] == "Cash in agreement value chosen" for r in h["items"])


def test_ignore_agreement_is_account_only():
    c, a = company()
    plan, proj, custs = setup(a, c["cid"])
    b = book(a, plan, proj, custs[3], choice="ignore")
    assert b["cash_in_agreement"] == "not_included"
    pr = b["pricing"]["price"]
    assert pr["total_agreement_value"] == 4040000 and pr["total_gst"] == 40000 and pr.get("agreement_base") in (None, 4000000), pr


def test_settings_bookings_switch_roundtrip():
    c, a = company()
    assert a.call("GET", "/settings/bookings")["applies"] is True
    assert a.call("PUT", "/settings/bookings", {"cash_popup": False})["cash_popup"] is False
    assert a.call("GET", "/settings/bookings")["cash_popup"] is False
    assert a.call("PUT", "/settings/bookings", {"cash_popup": True})["cash_popup"] is True
