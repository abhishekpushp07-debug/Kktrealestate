"""LR1 Launch reset — NON-DESTRUCTIVE. Never sends right phrase + right PIN."""
import httpx

API = "http://localhost:8001/api"
OWNER = {"code": "KK0001", "phone": "9876598001", "pin": "482916"}


def _tok(path, body):
    r = httpx.post(f"{API}{path}", json=body, timeout=30)
    assert r.status_code == 200, r.text[:200]
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def owner():
    return _tok("/auth/staff/login", OWNER)


def snapshot(h):
    b = httpx.get(f"{API}/bookings?limit=1", headers=h, timeout=30).json()["status_counts"]
    lr = httpx.get(f"{API}/admin/launch-reset", headers=h, timeout=60).json()
    return b, lr["delete"], lr["keep"]


def test_health_version():
    assert httpx.get(f"{API}/health", timeout=10).json()["version"] == "12.3.0"


def test_non_owner_403():
    for email in ["admin@kkt.in", "accounts@kkt.in", "sales@kkt.in", "employee@kkt.in"]:
        h = _tok("/auth/login", {"email": email, "password": "Kkt@12345"})
        me = httpx.get(f"{API}/auth/me", headers=h, timeout=30).json()
        assert not me.get("lr_card"), email
        for m, p in [("GET", "/admin/launch-reset"), ("GET", "/admin/launch-reset/status")]:
            assert httpx.request(m, f"{API}{p}", headers=h, timeout=30).status_code == 403, (email, p)
        r = httpx.post(f"{API}/admin/launch-reset/run", headers=h,
                       json={"keep_setup": True, "phrase": "RESET KK0001 FOR LAUNCH", "pin": "000000"}, timeout=30)
        assert r.status_code == 403, (email, r.text[:200])
    # no token / fake owner-app style key
    assert httpx.get(f"{API}/admin/launch-reset", timeout=30).status_code == 403
    assert httpx.get(f"{API}/admin/launch-reset", headers={"Authorization": "Bearer oak_fake"}, timeout=30).status_code == 403
    # other company owner
    h = _tok("/auth/staff/login", {"code": "TS7101", "phone": "9876571001", "pin": "582913"})
    assert httpx.get(f"{API}/admin/launch-reset", headers=h, timeout=30).status_code in (200, 403)


def test_owner_dry_run_plan_and_toggle():
    h = owner()
    before = snapshot(h)
    on = httpx.get(f"{API}/admin/launch-reset", headers=h, timeout=60).json()
    off = httpx.get(f"{API}/admin/launch-reset?keep_setup=false", headers=h, timeout=60).json()
    assert on["phrase"] == "RESET KK0001 FOR LAUNCH" and on["keep_setup"] is True
    assert on["projects"] and "projects" in on["keep"]
    assert "projects" not in off["keep"] or off["keep"] != on["keep"]
    assert snapshot(h) == before


def test_refusals_change_nothing():
    h = owner()
    before = snapshot(h)
    r = httpx.post(f"{API}/admin/launch-reset/run", headers=h,
                   json={"keep_setup": True, "phrase": "RESET KK0001 FOR LAUNC", "pin": OWNER["pin"]}, timeout=30)
    assert r.status_code == 400 and "PHRASE_MISMATCH" in r.text
    r = httpx.post(f"{API}/admin/launch-reset/run", headers=h,
                   json={"keep_setup": True, "phrase": "RESET KK0001 FOR LAUNCH", "pin": "111119"}, timeout=30)
    assert r.status_code == 403 and "WRONG_PIN" in r.text
    st = httpx.get(f"{API}/admin/launch-reset/status", headers=h, timeout=30).json()
    assert not st.get("live") and st.get("state") not in ("backup", "running")
    assert snapshot(h) == before
