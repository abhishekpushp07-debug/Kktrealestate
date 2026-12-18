# ruff: noqa: F403, F405 — shared helpers come from _b3 by design
import httpx, sys
sys.path.insert(0, "/app/backend")
from _b3 import *

def test_prefix_rule_unit():
    from services.staff_auth import code_prefix
    assert code_prefix("KKT Constructions") == "KK"
    assert code_prefix("A K Builders") == "AK"
    assert code_prefix("1st Homes") == "ST"

def test_code_validation_change_and_restore():
    sa = email_client("tscheck.b3sa@kkt.in")
    assert sa.get("/staff/company-code").json()["code"] == "KK0001"
    r = sa.put("/staff/company-code", json={"digits": "123", "confirm": True}); assert r.status_code in (400, 422), r.text
    assert sa.get("/staff/company-code/check", params={"digits": "0002"}).json()["available"] is True
    r = sa.put("/staff/company-code", json={"digits": "0002", "confirm": False})
    print("noconfirm", r.status_code, r.text[:200])
    try:
        r = sa.put("/staff/company-code", json={"digits": "0002", "confirm": True}); assert r.status_code == 200, r.text
        old = httpx.get(f"{BASE}/auth/staff/company", params={"code": "KK0001"}, headers=H())
        assert old.status_code in (400, 404) and "This company code does not exist" in old.text, old.text
        rq = request("KK0001", "tscheck-b3 oldcode", phone(), GOOD_PIN)
        assert "This company code does not exist" in rq.text, rq.text
        lg = pin_login("KK0001", "9876500042", "482917")
        assert lg.status_code == 401, lg.text  # generic wrong at sign-in
        print("signin old code:", lg.text)
        assert httpx.get(f"{BASE}/auth/staff/company", params={"code": "kk0002"}, headers=H()).status_code == 200
    finally:
        r = sa.put("/staff/company-code", json={"digits": "0001", "confirm": True}); assert r.status_code == 200, r.text
    assert sa.get("/staff/company-code").json()["code"] == "KK0001"
