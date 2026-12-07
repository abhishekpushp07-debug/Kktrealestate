"""MG / OA1+OA2 non-writing probes."""
import httpx

BASE = "http://localhost:8001/api/owner-app/v1"


def test_health():
    r = httpx.get(f"{BASE}/health", timeout=20)
    print(r.status_code, r.text[:200])
    assert r.status_code == 200
    j = r.json()
    for k in ("ok", "server_time", "min_app_version"):
        assert k in j, j


def test_me_and_lock_state_need_key():
    for p in ("/me", "/lock-state"):
        r = httpx.get(BASE + p, timeout=20)
        print(p, r.status_code, r.text[:150])
        assert r.status_code == 401, (p, r.text)


def test_link_non_home_company_refused():
    r = httpx.post(f"{BASE}/link", json={"company_code": "TS7101", "phone": "9876571001", "pin": "582913",
                                          "device_id": "e2e-device-0001", "device_name": "e2e"}, timeout=20)
    print(r.status_code, r.text[:200])
    assert r.status_code == 404, r.text
    assert r.json().get("code") == "NOT_FOUND", r.text
