"""JRN-1015 + JRN-1016 refusal + JRN-1010 health: owner-app contract and stranger refusals (no KKT writes)."""
import httpx
B = "http://localhost:8001/api"

def test_health_r12():
    j = httpx.get(B + "/health").json(); print(j.get("version"), j.get("build"))
    assert j["status"] == "ok" and j["version"] == "12.0.0"

def test_openapi_owner_app_routes():
    r = httpx.get(B + "/openapi.json", timeout=60); assert r.status_code == 200
    paths = r.json()["paths"]; P = "/api/owner-app/v1/sales/"
    need = [P + "towers/{block_id}/grid", P + "flats/{flat_id}/present", P + "customers", P + "flats/{flat_id}/hold",
            P + "bookings", P + "bookings/{booking_id}", P + "payments", P + "documents/request", "/api/owner-app/v1/books"]
    missing = [p for p in need if p not in paths]; assert not missing, missing
    assert "post" in paths[P + "bookings"] and "get" in paths[P + "bookings/{booking_id}"] and "post" in paths[P + "payments"]

def test_link_non_home_refused():
    r = httpx.post(B + "/owner-app/v1/link", json={"company_code": "TS7101", "phone": "9876571001", "pin": "582913", "device_id": "tscheck-r12a-dev1", "device_name": "tscheck"})
    print("link", r.status_code, r.text[:150]); assert r.status_code == 404 and "NOT_FOUND" in r.text

def test_strangers_get_401():
    routes = ["/owner-app/v1/sales/projects", "/owner-app/v1/sales/customers", "/owner-app/v1/sales/bookings",
              "/owner-app/v1/sales/payments", "/owner-app/v1/sales/documents/register", "/owner-app/v1/books/kinds"]
    for h in ({}, {"Authorization": "Bearer tscheck-fake-key-123456"}):
        for rt in routes:
            r = httpx.get(B + rt, headers=h)
            assert r.status_code == 401, (rt, h, r.status_code, r.text[:200])
            assert "items" not in r.text
        r = httpx.post(B + "/owner-app/v1/sales/payments", json={}, headers=h); assert r.status_code == 401, r.text[:200]
        r = httpx.post(B + "/owner-app/v1/books", json={}, headers=h); assert r.status_code == 401, r.text[:200]
