"""Owner decision A (one advance number) + server hardening (health pool, CORS, openapi)."""
import httpx
BASE = "http://localhost:8001/api"


def test_advance_one_number(api):
    a = api.get("/reports/advances").json()
    labels = {k["label"]: k["value_paise"] for k in a["kpis"]}
    for l in ["Cash advance", "Account advance", "Other charges advance", "Total advance"]:
        assert l in labels, labels
    assert labels["Cash advance"] + labels["Account advance"] + labels["Other charges advance"] == labels["Total advance"]
    o = api.get("/reports/v3/outstanding").json()["totals"]["advance_paise"]
    o2 = api.get("/reports/outstanding-v2").json()["totals"]["advance_paise"]
    ah = api.get("/reports/v3/advance-holders").json()["totals"]["advance_total"]
    assert labels["Total advance"] == o == o2 == ah, (labels, o, o2, ah)


def test_health_pool_and_mode():
    h = httpx.get(f"{BASE}/health").json()
    assert "transaction_mode" in h
    pool = h.get("pool") or h.get("db_pool") or {}
    assert pool, f"no pool info in /api/health: {sorted(h)}"
    assert pool.get("max") == 40 and pool.get("min") == 2, pool


def test_cors_evil_origin():
    r = httpx.get(f"{BASE}/health", headers={"Origin": "https://evil.example"})
    acs = [k for k in r.headers if k.lower().startswith("access-control-")]
    assert not acs, acs
    r = httpx.options(f"{BASE}/health", headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "GET"})
    acs = [k for k in r.headers if k.lower().startswith("access-control-")]
    assert not acs, acs


def test_openapi():
    assert httpx.get(f"{BASE}/openapi.json").status_code == 200
