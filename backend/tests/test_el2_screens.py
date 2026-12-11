"""EL2 REQ-1387 (JRN-812): the Settings → Emergency Lock card flag — the home company's Owner only."""

import os

import requests

from tests.conftest import BASE, TEST_PASSWORD, session_token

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
