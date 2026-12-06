from _a56 import login, ok, classic, fy
def test_sal4_team_ties_and_enq5():
    c = login("admin@kkt.in"); a, b = fy(c, "sales-team")
    j = ok(c, "SAL-4", from_date=a, to_date=b); k = classic(c, "sales-team")["totals"]
    assert j["totals"]["bookings"] == k["bookings"] and j["totals"]["booked"] == k["sold_paise"], (j["totals"], k)
    e5 = {t["owner"]: t for t in ok(c, "ENQ-5")["team"]}
    for p in j["people"]:
        n = p.get("name") or p.get("sales_person") or p.get("person")
        if n in e5: assert p.get("leads_booked", p.get("converted")) == e5[n]["converted"], (p, e5[n])
def test_sal5_health_bands():
    c = login("admin@kkt.in"); j = ok(c, "SAL-5"); k = classic(c, "booking-health")["totals"]["health_counts"]
    t = j["totals"]
    assert (t["healthy"], t["watch"], t["at_risk"]) == (k["Healthy"], k["Watch"], k["At risk"]), (t, k)
    assert all(r["health"] in ("Healthy", "Watch", "At risk") and r["why"] for r in j["rows"])
    assert len({r["booking_id"] for r in j["rows"]}) == len(j["rows"])
