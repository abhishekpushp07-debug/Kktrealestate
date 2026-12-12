"""EL2 REQ-1387 (JRN-812): the Settings → Emergency Lock card flag — the home company's Owner only."""

import json
import os
import re
import time

import pytest
import requests

from tests.conftest import BASE, TEST_PASSWORD, session_token
from tests.test_el1_emergency_lock import DB, LOCK, UNLOCK, _ip, _staff, el  # noqa: F401 — the hermetic lock fixture

pytestmark = pytest.mark.load_sensitive  # ELT: uses the same module-held lock fixture

API = f"{BASE}/api"


def _owner():  # a fresh Owner session (a lock in an earlier test ended the fixture's)
    tok = session_token(os.environ["OWNER_BOOTSTRAP_EMAIL"].strip().lower(), os.environ["OWNER_BOOTSTRAP_PASSWORD"])
    return {"Authorization": f"Bearer {tok}"}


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
    r = requests.put(f"{API}/emergency-lock", json={"password": pw, "lock_code": LOCK, "unlock_code": UNLOCK}, headers=_owner(), timeout=60)  # fmt: skip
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
    fresh = requests.post(f"{API}/auth/login", json={"email": "admin@kkt.in", "password": TEST_PASSWORD}, headers=_ip(), timeout=30).json()  # fmt: skip
    r = s.post(f"{API}/auth/refresh", json=body, timeout=30)  # a white tab asking after the unlock (EL2-r1)
    assert r.status_code == 401 and r.json()["code"] == "SESSION_ENDED", r.text  # sessions stay ended …
    r = requests.post(f"{API}/auth/refresh", json={"refresh_token": fresh["refresh_token"]}, timeout=30)
    assert r.status_code == 200, r.text  # … and that probe is not a reuse alarm: the new session lives


def test_the_lock_pulse_answers_from_the_token_alone(el):  # noqa: F811
    from deps import create_access_token

    ghost = create_access_token({"id": "el2-no-such-user", "company_id": el["home"]})  # no user row: no lookup
    pulse = lambda t: requests.get(f"{API}/auth/lock-pulse", headers={"Authorization": f"Bearer {t}"}, timeout=30)  # noqa: E731
    assert pulse(ghost).status_code == 204
    assert requests.get(f"{API}/auth/lock-pulse", timeout=30).status_code == 401
    pw = os.environ["OWNER_BOOTSTRAP_PASSWORD"]
    DB.rate_limits.delete_many({"bucket": {"$regex": "^el-set:"}})
    r = requests.put(f"{API}/emergency-lock", json={"password": pw, "lock_code": LOCK, "unlock_code": UNLOCK}, headers=_owner(), timeout=60)  # fmt: skip
    assert r.status_code == 200, r.text
    assert _staff(LOCK).status_code == 409
    r = pulse(ghost)
    assert r.status_code == 409 and r.json()["code"] == "LOCKED", r.text
    assert _staff(UNLOCK).json() == {"unlocked": True}
    time.sleep(3)
    assert pulse(ghost).status_code == 204


HIDE = re.compile(r"[Ee]mergency|EMERGENCY|lock-pulse|/panic|(?<![A-Za-z0-9_])el\.[a-z_]+")
PLACES = re.compile(r"^/api/(admin|ops|audit|history|health|metrics|system|propagation|notifications|activity|speed|dashboard|home|alerts|jobs)")  # fmt: skip


def test_a_home_super_admin_sees_no_el_word_anywhere(el):  # noqa: F811
    """Runs after the lock/unlock above: history rows, alerts and metrics exist. Super Admin ≠ Owner sees none of it."""
    assert DB.audit_logs.count_documents({"action": {"$regex": "^el\\."}, "company_id": el["home"]}) > 0
    spec = requests.get(f"{API}/openapi.json", timeout=60).text
    assert not HIDE.search(spec), HIDE.search(spec)  # the public route list carries no EL route
    adm = {"Authorization": f"Bearer {session_token('admin@kkt.in', TEST_PASSWORD)}"}
    paths = [p for p, ops in json.loads(spec)["paths"].items() if "get" in ops and "{" not in p and PLACES.match(p)]
    paths += [
        f"/api/audit-logs/entity/company/{el['home']}?include_archive=true",  # the Settings History button
        "/api/audit-logs?page_size=200",
        "/api/history?page_size=200",
    ]
    seen = {}
    for p in paths:
        r = requests.get(f"{BASE}{p}", headers=adm, timeout=120)
        seen[p] = r.status_code
        if not re.search(r"json|text|csv", r.headers.get("content-type", "")):
            continue  # a PDF / zip is binary noise for a text grep
        text = r.text.replace("test_el1_emergency_lock.py", "")  # the lab's own pytest command line (process info)
        m = HIDE.search(text)
        assert not m, (p, text[max(0, m.start() - 80) : m.end() + 40])
    assert sum(1 for s in seen.values() if s == 200) >= 15, seen
    mine = requests.get(f"{API}/audit-logs/entity/company/{el['home']}?include_archive=true", headers=_owner(), timeout=60).text  # fmt: skip
    assert re.search(r"el\.(locked|codes_set|unlocked)", mine)  # the Owner still sees his history
