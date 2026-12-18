# ruff: noqa: F403, F405
# After the browser check b1b-untick-fin3-family saves the tscheck-b1-ui-541088 role
# with FIN-3 unticked, that role's user must get 403 on FIN-3 while siblings open.
import httpx
from _b1b import *

BASE = "http://localhost:8001/api"


def test_ui_saved_role_fin3_closed_siblings_open():
    r = httpx.post(f"{BASE}/auth/login", json={"email": "tscheck.b1ui541088@kkt.in", "password": "Kkt@12345"}, timeout=60)
    assert r.status_code == 200, r.text[:200]
    tok = r.json().get("access_token") or r.json().get("token")
    with httpx.Client(base_url=BASE, headers={"Authorization": f"Bearer {tok}"}, cookies=r.cookies) as c:
        assert pw_run(c, "FIN-3") == 403
        for k in ("FIN-1", "FIN-2", "FIN-4", "FIN-5"):
            assert pw_run(c, k) == 200, k
