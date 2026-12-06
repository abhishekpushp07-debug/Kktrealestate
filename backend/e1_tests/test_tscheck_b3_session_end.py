# ruff: noqa: F403, F405 — shared helpers come from _b3 by design
from _b3 import *
from tests.sample_hosts import running_preview_url

PUB = running_preview_url() + "/api"


def test_set_pin_ends_access_token_immediately():
    sa = email_client("tscheck.b3sa@kkt.in")
    ph, uid = new_staff(sa, "sesend")
    tok = pin_login(CODE, ph, GOOD_PIN).json()["access_token"]
    s = tok_client(tok); assert s.get("/auth/me").status_code == 200
    em = email_client("tscheck.b3email@kkt.in")
    assert em.get("/auth/me").status_code == 200
    assert sa.post(f"/staff/users/{uid}/pin", json={"generate": True}).status_code == 200
    r = s.get("/auth/me"); assert r.status_code == 401, r.text
    assert "SESSION_ENDED" in r.text, r.text
    assert em.get("/auth/me").status_code == 200  # email users unaffected


def test_change_pin_keeps_current_ends_others():
    sa = email_client("tscheck.b3sa@kkt.in")
    ph, uid = new_staff(sa, "chg")
    a = tok_client(pin_login(CODE, ph, GOOD_PIN).json()["access_token"])
    b = tok_client(pin_login(CODE, ph, GOOD_PIN).json()["access_token"])
    r = a.post("/auth/staff/change-pin", json={"current_pin": GOOD_PIN, "new_pin": GOOD_PIN2, "confirm_pin": GOOD_PIN2})
    assert r.status_code == 200, r.text
    assert tok_client(r.json()["access_token"]).get("/auth/me").status_code == 200  # current session continues with re-issued token
    assert b.get("/auth/me").status_code == 401


def test_xff_spoof_no_new_bucket_public():
    # login endpoint through real ingress; wrong password on a nonexistent tscheck account
    codes = []
    for i in range(14):
        r = httpx.post(f"{PUB}/auth/login", json={"email": f"tscheck-xff{i}@nowhere.in", "password": "x"}, timeout=30)
        codes.append(r.status_code)
        if r.status_code == 429:
            break
    assert 429 in codes, codes
    r = httpx.post(f"{PUB}/auth/login", json={"email": "tscheck-xffz@nowhere.in", "password": "x"},
                   headers={"X-Forwarded-For": "8.8.4.4"}, timeout=30)
    assert r.status_code == 429, (codes, r.status_code, r.text[:200])
