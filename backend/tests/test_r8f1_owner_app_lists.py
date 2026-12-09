"""R8 D1 (Release-8 gate, MC4 scan): a non-home company's permission lists never show the owner-app module ("Owner app (हिंदू)");
the home company still sees it."""

import requests

from tests.conftest import BASE, BYPASS_TOKEN, TEST_PASSWORD, session_token

API = f"{BASE}/api"
LISTS = ("/permissions", "/admin/access/tree", "/admin/access/registry")


def _other() -> dict:
    r = requests.post(f"{API}/auth/staff/login", json={"code": "TS7101", "phone": "9876571001", "pin": "582913"},
                      headers={"X-Rate-Limit-Bypass": BYPASS_TOKEN}, timeout=30)  # fmt: skip
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_a_non_home_company_sees_no_owner_app_module_in_any_permission_list():
    h = _other()
    for path in LISTS:
        r = requests.get(f"{API}{path}", headers=h, timeout=30)
        assert r.status_code == 200, (path, r.status_code)
        assert "ownerapp" not in r.text and "हिंदू" not in r.text and "Owner app" not in r.text, path


def test_the_home_company_still_sees_it():
    h = {"Authorization": f"Bearer {session_token('admin@kkt.in', TEST_PASSWORD)}"}
    for path in LISTS:
        r = requests.get(f"{API}{path}", headers=h, timeout=30)
        assert r.status_code == 200 and "ownerapp.phone.link" in r.text and "Owner app (हिंदू)" in r.text, path
