from _a4 import login, ok
def test_prj4_measures():
    j = ok(login("admin@kkt.in"), 4)
    assert set(j["measures"]) >= {"sold_pct", "value_sold", "collected_pct", "due", "construction_pct", "avg_rate"}
    assert j["towers"] and j["projects"]
def test_prj5_tscheck_a4():
    rows = [r for r in ok(login("admin@kkt.in"), 5)["rows"] if r["tower"] == "tscheck-a4 Tower"]
    s = {r["stage"]: r for r in rows}
    assert s["1. Foundation"]["state"] == "On time"
    p = s["2. Plinth"]; assert p["state"] == "Running late" and p["baseline"] == "2026-10-20" and 38 <= p["delay_days"] <= 45, p
    assert "Not yet scheduled" in s["3. 1st Slab"]["state"]
