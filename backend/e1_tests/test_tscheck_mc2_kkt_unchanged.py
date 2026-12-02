"""JRN-567 KKT unchanged: KKT history/sign-ins show no tscheck-company events; KKT data loads."""
import httpx
from _mc2 import post, BASE, cli, company

PW = "Kkt@12345"


def _kkt(email):
    r = post("/auth/login", {"email": email, "password": PW})
    assert r.status_code == 200, r.text[:200]
    return cli(r.json()["access_token"])


def test_kkt_history_has_no_tscheck_company_events():
    c = company()
    k = _kkt("tscheck.b2owner@kkt.in")
    h = k.get("/history", params={"limit": 200})
    assert h.status_code == 200
    t = h.text
    for needle in [c["phone"], "tscheck Gamma", "tscheck Alpha Builders", "tscheck Beta Homes", "9876501001", "9876502002"]:
        assert needle not in t, needle


def test_kkt_core_screens_have_data():
    for email in ["tscheck.b2owner@kkt.in", "accounts.ao@kkt.in", "sales@kkt.in"]:
        k = _kkt(email)
        assert k.get("/dashboard/home").status_code == 200
        b = k.get("/bookings")
        assert b.status_code == 200 and b.json()["total"] > 0, email
