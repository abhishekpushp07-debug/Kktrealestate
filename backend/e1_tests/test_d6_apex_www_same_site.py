# D6: apex ≡ www for D4 host match; live site (apex/www) never allows demo logins; lookalikes refused
import os
from types import SimpleNamespace

import pytest
import requests

import supa
from services.owner_bootstrap import demo_login_allowed
from tests.sample_hosts import PREVIEW_HOST

# The public preview ingress overwrites X-Forwarded-Host with the real preview host, so the header checks must go to the
# backend directly (same as tests/test_owner_bootstrap.py when REACT_APP_BACKEND_URL is not exported).
BASE = os.environ.get("D6_BACKEND_BASE", "http://localhost:8001").rstrip("/") + "/api"
LOOKALIKES = (
    "www.billpe.com.evil.io",
    "evilbillpe.com",
    "kkt.billpe.com",
    "www.www.billpe.com",
    "app.billpe.com",
    "billpe.com.evil.io",
    "billpe.co",
    "wwwbillpe.com",
)


def _env(monkeypatch, erp):
    monkeypatch.setenv("ERP_PUBLIC_URL", erp)
    monkeypatch.setenv("SUPABASE_URL", "https://liveprojectref0000000.supabase.co")
    monkeypatch.setenv("SUPABASE_SERVICE_ROLE_KEY", "k")
    monkeypatch.setenv("SUPABASE_PREVIEW_PROJECT_REF", "previewref000000000")
    monkeypatch.setattr(supa, "is_real", lambda: True)
    monkeypatch.setattr(supa, "_HOST", {"match": False, "mismatch": None})


def req(h):
    return SimpleNamespace(headers={"x-forwarded-host": h})


# same_site unit
def test_same_site_pairs():
    for a in ("www.billpe.com", "billpe.com"):
        for b in ("www.billpe.com", "billpe.com"):
            assert supa.same_site(a, b)
    for h in LOOKALIKES:
        assert not supa.same_site(h, "www.billpe.com"), h
        assert not supa.same_site(h, "billpe.com"), h
    assert not supa.same_site("", "") and not supa.same_site("billpe.com", "")


# note_host / active / host_mismatch
@pytest.mark.parametrize("erp", ["https://www.billpe.com", "https://billpe.com", "https://www.billpe.com/"])
@pytest.mark.parametrize("host", ["www.billpe.com", "billpe.com", "WWW.BillPe.com:443", "billpe.com, x.evil.io"])
def test_note_host_match(monkeypatch, erp, host):
    _env(monkeypatch, erp)
    if not hasattr(supa, "_cfg"):
        pytest.skip("no _cfg")
    supa.note_host(host, "/api/dashboard")
    assert supa._HOST["match"] is True and supa.host_mismatch() is None and supa.host_ok()


@pytest.mark.parametrize("erp", ["https://www.billpe.com", "https://billpe.com"])
@pytest.mark.parametrize("host", LOOKALIKES)
def test_note_host_mismatch(monkeypatch, erp, host):
    _env(monkeypatch, erp)
    supa.note_host(host, "/api/dashboard")
    assert not supa.host_ok() and not supa.active()
    assert supa.host_mismatch() == (supa.expected_host(), host)


def test_foreign_host_after_verification_changes_nothing(monkeypatch):
    _env(monkeypatch, "https://www.billpe.com")
    supa.note_host("billpe.com", "/api/x")
    supa.note_host("www.billpe.com.evil.io", "/api/x")  # no latch (iteration_31): verified stays verified
    assert supa.active() and supa.host_mismatch() is None


def test_health_paths_ignored(monkeypatch):
    _env(monkeypatch, "https://www.billpe.com")
    supa.note_host("evilbillpe.com", "/api/health")
    assert supa.host_mismatch() is None and supa._HOST["match"] is False


# demo login host gate
@pytest.mark.parametrize("erp", ["https://www.billpe.com", "https://billpe.com"])
@pytest.mark.parametrize("extra", ["", "billpe.com,www.billpe.com", "*billpe.com*,*"])
def test_demo_refused_on_live(monkeypatch, erp, extra):
    monkeypatch.setenv("ERP_PUBLIC_URL", erp)
    monkeypatch.setenv("DEMO_LOGIN_HOSTS", extra)
    for h in ("billpe.com", "www.billpe.com", "WWW.BILLPE.COM:443"):
        assert not demo_login_allowed(req(h)), (erp, extra, h)


def test_demo_lookalikes_refused_preview_allowed(monkeypatch):
    monkeypatch.setenv("ERP_PUBLIC_URL", "https://www.billpe.com")
    monkeypatch.setenv("DEMO_LOGIN_HOSTS", "")
    for h in LOOKALIKES:
        assert not demo_login_allowed(req(h)), h
    assert demo_login_allowed(req(PREVIEW_HOST))
    assert not demo_login_allowed(req("x.preview.emergentagent.com.evil.io"))


# live preview backend
@pytest.mark.parametrize("h", ["www.billpe.com", "billpe.com"])
def test_live_login_options(h):
    r = requests.get(f"{BASE}/auth/login-options", headers={"X-Forwarded-Host": h}, timeout=15)
    assert r.status_code == 200 and r.json()["demo_accounts"] is False


def test_live_demo_login_refused_www():
    pw = os.environ.get("DEMO_PASSWORD") or "Kkt@12345"
    r = requests.post(
        f"{BASE}/auth/login",
        json={"email": "admin@kkt.in", "password": pw},
        headers={"X-Forwarded-Host": "www.billpe.com"},
        timeout=15,
    )
    assert r.status_code in (401, 403), r.text
    assert r.json().get("code") == "DEMO_LOGIN_DISABLED" or "demo" in r.text.lower()
