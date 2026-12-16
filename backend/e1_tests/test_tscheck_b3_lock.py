# ruff: noqa: F403, F405 — shared helpers come from _b3 by design
from _b3 import *

def test_wrong_pin_lock_unlock():
    sa = email_client("tscheck.b3sa@kkt.in")
    ph, uid = new_staff(sa, "lock")
    assert "Company code, phone or PIN is wrong" in pin_login("ZZ0001", ph, GOOD_PIN).text
    assert "Company code, phone or PIN is wrong" in pin_login(CODE, phone(), GOOD_PIN).text
    rs = [pin_login(CODE, ph, "290471") for _ in range(5)]
    assert all("Company code, phone or PIN is wrong" in r.text for r in rs[:4]), [r.text for r in rs]
    assert rs[4].status_code == 423 and "Too many wrong PINs. Try again in 15 minutes or ask your Owner." in rs[4].text, rs[4].text
    r = pin_login(CODE, ph, GOOD_PIN); assert r.status_code == 423, r.text
    assert sa.get("/staff/pin-status").json()["items"][uid]["locked"] is True
    assert sa.post(f"/staff/users/{uid}/unlock").status_code == 200
    r = pin_login(CODE, ph, GOOD_PIN); assert r.status_code == 200, r.text
