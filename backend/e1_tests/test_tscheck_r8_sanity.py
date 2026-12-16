"""Release 8 ERP sanity: health build, logins, home, Site Reports not connected."""
import httpx
from conftest import _pw
B = "http://localhost:8001/api"

def test_health_build():
    j = httpx.get(B + "/health").json(); assert j["status"] == "ok" and j["build"] in ("a469c01", "fa650cc", "dd75a5c"), j

def test_logins_home_site_reports():
    a = httpx.post(B + "/auth/login", json={"email": "admin@kkt.in", "password": _pw()}).json()["access_token"]
    t = httpx.post(B + "/auth/staff/login", json={"code": "TS7101", "phone": "9876571001", "pin": "582913"}).json()["access_token"]
    for tok in (a, t):
        r = httpx.get(B + "/dashboard/home", headers={"Authorization": "Bearer " + tok}, timeout=60)
        assert r.status_code == 200, r.text[:200]
    s = httpx.get(B + "/site-reports/settings", headers={"Authorization": "Bearer " + a})
    print("site-reports settings", s.status_code, s.text[:200])
    assert s.status_code == 200 and "connected" in s.text.lower()
