from _a56 import login, ok, classic, fy
def test_sal1_register_ties():
    c = login("admin@kkt.in"); j = ok(c, "SAL-1"); k = classic(c, "booking-register")
    assert len(j["register"]) == len(k["rows"])
    assert {r["booking_number"] for r in j["register"]} == {r.get("booking_number") for r in k["rows"]}
    assert sum(r["value"] for r in j["register"]) == k["totals"]["agreement_value"], (sum(r["value"] for r in j["register"]), k["totals"])
def test_sal2_velocity_and_summary():
    c = login("admin@kkt.in"); j = ok(c, "SAL-2"); v = classic(c, "sales-velocity")["totals"]
    assert j["totals"]["per_month"] == v["per_month"] == round(v["m6"] / 6, 2), (j["totals"], v)
    assert j["totals"]["months_left"] == v["months_left"] and j["totals"]["unsold"] == v["unsold"]
    a, b = fy(c, "sales-summary"); jf = ok(c, "SAL-2", from_date=a, to_date=b); s = classic(c, "sales-summary")["totals"]
    assert jf["totals"]["units"] == s["bookings"] and jf["totals"]["value"] == s["agreement_value"], (jf["totals"], s)
def test_sal3_discounts_and_price_changes():
    c = login("admin@kkt.in"); a, b = fy(c, "discount-register")
    j = ok(c, "SAL-3", from_date=a, to_date=b); k = classic(c, "discount-register")["totals"]
    assert j["totals"]["discount"] == k["discount_paise"] and j["totals"]["list"] == k["list_paise"], (j["totals"], k)
    assert "approved by" not in str(j).lower() and all("recorded_by" in r for r in j["discounts"])
    v2 = [p for p in ok(c, "SAL-3")["price_changes"] if p["name"] == "tscheck-a6 v2"]
    assert v2 and all(r["change"] == 250 for r in v2[0]["rates"]) and v2[0]["applied_count"] == 0, v2
