# PRS1 / BUG-2: the website price for C-1402 (Tower C, SGH). Read-only (POST /price is a calculator).
import httpx
BASE = "http://localhost:8001/api"
C1402 = "f3d4c3ea-e90b-4622-ab3b-58b3c212a930"

def test_website_price_c1402(api):
    r = api.post(f"/flat-cost/{C1402}/price", json={"p5": 0})
    assert r.status_code == 200, r.text[:300]
    p = r.json()
    assert p["model"] == "3j-v2"
    assert (p["total_before_gst"], p["total_gst"], p["total_deal_value"]) == (7528800, 376440, 7905240)

def test_present_cost_sheet_needs_device_key():
    r = httpx.post(f"{BASE}/owner-app/v1/sales/flats/{C1402}/present/cost-sheet", json={}, timeout=30)
    assert r.status_code == 401, r.text[:200]
