from _r1 import TA
def test_tower_a(api):
    j = api.post("/universal/reports/tower-complete", json={"filters": {"towers": [TA]}}).json()
    assert "Tower A" in j["scope"] and j["kpis"] and j["grid"] and j["ageing"]
    assert all(r["tower"] == "Tower A" for r in j["regular"] + j["family"])
    assert all(r["total_due"] >= 0 for r in j["regular"] + j["family"])
    assert all(r["customer_type"] == "Regular" for r in j["regular"])
