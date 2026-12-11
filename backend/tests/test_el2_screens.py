"""EL2 REQ-1387 (JRN-812): the Settings → Emergency Lock card flag — the home company's Owner only."""

import os
import time

import requests

from tests.conftest import BASE, TEST_PASSWORD, session_token
from tests.test_el1_emergency_lock import DB, LOCK, UNLOCK, _ip, _staff, el  # noqa: F401 — the hermetic lock fixture

API = f"{BASE}/api"


def _me(token):
    return requests.get(f"{API}/auth/me", headers={"Authorization": f"Bearer {token}"}, timeout=30).json()


def test_only_the_home_owner_gets_the_emergency_lock_card():
    owner = session_token(os.environ["OWNER_BOOTSTRAP_EMAIL"].strip().lower(), os.environ["OWNER_BOOTSTRAP_PASSWORD"])
    assert _me(owner)["el_card"] is True
    assert _me(session_token("admin@kkt.in", TEST_PASSWORD))["el_card"] is False
    from tests.test_mc2_company import _create

    _, out = _create()  # a new company's own Owner: no card, no EL word
    me = _me(out["access_token"])
    assert me["el_card"] is False and "emergency" not in str(me).lower()


def test_a_reload_under_the_lock_gets_409_not_the_sign_in_form(el):  # noqa: F811
    pw = os.environ["OWNER_BOOTSTRAP_PASSWORD"]
    DB.rate_limits.delete_many({"bucket": {"$regex": "^el-set:"}})  # the EL1 module used this window's 5 saves
    r = requests.put(f"{API}/emergency-lock", json={"password": pw, "lock_code": LOCK, "unlock_code": UNLOCK}, headers=el["owner"], timeout=60)  # fmt: skip
    assert r.status_code == 200, r.text
    s = requests.Session()
    r = s.post(
        f"{API}/auth/login", json={"email": "admin@kkt.in", "password": TEST_PASSWORD}, headers=_ip(), timeout=30
    )
    assert r.status_code == 200, r.text
    body = {"refresh_token": r.json()["refresh_token"]}  # what the cookie carries for the SPA
    assert _staff(LOCK).status_code == 409
    r = s.post(f"{API}/auth/refresh", json=body, timeout=30)
    assert r.status_code == 409 and r.json()["code"] == "LOCKED", r.text  # the website shows the curtain
    assert _staff(UNLOCK).json() == {"unlocked": True}
    time.sleep(3)
    assert s.post(f"{API}/auth/refresh", json=body, timeout=30).status_code == 401  # sessions stay ended
