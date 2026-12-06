# ruff: noqa: F403, F405 — shared helpers come from _b3 by design
from _b3 import *

def test_set_pin_temp_change_pin():
    sa = email_client("tscheck.b3sa@kkt.in")
    ph, uid = new_staff(sa, "pin")
    old = pin_login(CODE, ph, GOOD_PIN).json()
    s = tok_client(old["access_token"]); assert s.get("/auth/me").status_code == 200
    r = sa.post(f"/staff/users/{uid}/pin", json={"generate": True}); assert r.status_code == 200, r.text
    temp = r.json()["pin"]; assert len(temp) == 6 and r.json()["temporary"] is True
    # existing session ended (refresh revoked); access-token may live until expiry -> check refresh
    lg = pin_login(CODE, ph, temp).json(); assert lg.get("pin_change_required") and "access_token" not in lg, lg
    assert tok_client(lg["pin_token"]).get("/auth/me").status_code == 401
    r = httpx.post(f"{BASE}/auth/staff/first-pin", json={"pin_token": lg["pin_token"], "new_pin": "111111", "confirm_pin": "111111"}, headers=H())
    assert "Choose a harder PIN" in r.text, r.text
    r = httpx.post(f"{BASE}/auth/staff/first-pin", json={"pin_token": lg["pin_token"], "new_pin": GOOD_PIN2, "confirm_pin": GOOD_PIN2}, headers=H())
    assert r.status_code == 200 and r.json().get("access_token"), r.text
    me = tok_client(r.json()["access_token"])
    r = me.post("/auth/staff/change-pin", json={"current_pin": "000999", "new_pin": "395817", "confirm_pin": "395817"})
    assert r.status_code == 400 and "Current PIN is wrong" in r.text
    r = me.post("/auth/staff/change-pin", json={"current_pin": GOOD_PIN2, "new_pin": "395817", "confirm_pin": "395817"}); assert r.status_code == 200, r.text
    assert pin_login(CODE, ph, GOOD_PIN2).status_code == 401
    assert pin_login(CODE, ph, "395817").status_code == 200

def test_old_session_refresh_revoked_after_set_pin():
    sa = email_client("tscheck.b3sa@kkt.in")
    ph, uid = new_staff(sa, "sess")
    r = pin_login(CODE, ph, GOOD_PIN); assert r.status_code == 200
    rt2 = r.cookies
    def ref(): return httpx.post(f"{BASE}/auth/refresh", cookies=rt2, headers={**H(), "X-CSRF-Token": rt2.get("kkt_csrf")})
    ok = ref(); assert ok.status_code == 200, ok.text
    rt2 = ok.cookies or rt2
    assert sa.post(f"/staff/users/{uid}/pin", json={"generate": True}).status_code == 200
    rr = ref(); assert rr.status_code == 401, rr.text

def test_email_user_with_pin_both_ways():
    sa = email_client("tscheck.b3sa@kkt.in")
    em = email_client("tscheck.b3email@kkt.in")
    uid = em.get("/auth/me").json()["id"]
    ph = "9876500033"
    r = sa.post(f"/staff/users/{uid}/pin", json={"pin": GOOD_PIN}); assert r.status_code == 200, r.text
    lg = pin_login(CODE, ph, GOOD_PIN).json()
    if lg.get("pin_change_required"):
        lg = httpx.post(f"{BASE}/auth/staff/first-pin", json={"pin_token": lg["pin_token"], "new_pin": GOOD_PIN2, "confirm_pin": GOOD_PIN2}, headers=H()).json()
    pc = tok_client(lg["access_token"])
    em = email_client("tscheck.b3email@kkt.in")
    a, b = em.get("/auth/me").json(), pc.get("/auth/me").json()
    assert a["id"] == b["id"] and sorted(a.get("permissions", [])) == sorted(b.get("permissions", []))
    for c in (em, pc):
        assert c.post("/powerful/fin/FIN-2", json={"filters": {}}).status_code == 200
        assert c.post("/powerful/fin/FIN-1", json={"filters": {}}).status_code == 403
