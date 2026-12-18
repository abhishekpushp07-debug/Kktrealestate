"""KKT unchanged: Owner-level, Account-only, Sales load data; sign-up off on a production-like boot (builder Q-203 test)."""
import subprocess
import pytest
from _mc3 import cli


@pytest.mark.parametrize("who", ["kkt", "kkt:accounts.ao@kkt.in", "kkt:sales@kkt.in"])
def test_kkt_roles_load(who):
    c = cli(who)
    assert c.get("/dashboard/home").status_code == 200
    bk = c.get("/bookings")
    assert bk.status_code == 200 and bk.json().get("items")
    r = c.post("/powerful/fin/FIN-3", json={"filters": {}})
    assert r.status_code in (200, 403), r.status_code
    if who != "kkt:sales@kkt.in":
        assert r.status_code == 200 and r.json()["totals"]
    if who == "kkt:accounts.ao@kkt.in":
        assert r.json().get("account_only") is True
    if who == "kkt":
        assert c.get("/history", params={"limit": 20}).json().get("items")
        assert c.get("/payments").json().get("items")


def test_prod_boot_signup_off():
    p = subprocess.run(["python", "-m", "pytest", "-q", "-p", "no:cacheprovider", "-o", "addopts=",
                        "tests/test_mc2_company.py::test_production_like_boot_has_signup_off",
                        "tests/test_mc2_company.py::test_sink_refused_on_production"],
                       cwd="/app/backend", capture_output=True, text=True, timeout=900)
    print(p.stdout[-800:])
    assert p.returncode == 0 and "2 passed" in p.stdout, p.stdout[-1500:] + p.stderr[-500:]
