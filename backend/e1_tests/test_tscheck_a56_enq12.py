from _a56 import login, ok, classic, fy
def test_enq1_funnel_ties_classic():
    c = login("admin@kkt.in"); a, b = fy(c, "lead-funnel")
    j = ok(c, "ENQ-1", from_date=a, to_date=b); k = classic(c, "lead-funnel")["totals"]
    assert j["totals"]["inquiries"] == k["leads"] and j["totals"]["booked"] == k["converted_n"] and j["totals"]["lost"] == k["lost_n"], (j["totals"], k)
    assert all(t["ok"] for t in j["ties"]) and len(j["compare"]) == 2
    assert all("pct" in str(s.keys()) for s in j["steps"]), j["steps"][0]
def test_enq2_sources_tie_classic():
    c = login("admin@kkt.in"); a, b = fy(c, "source-performance")
    j = ok(c, "ENQ-2", from_date=a, to_date=b); k = classic(c, "source-performance")
    t = j["totals"]
    assert (t["leads"], t["bookings"], t["booked_value"]) == (k["totals"]["leads"], k["totals"]["converted"], k["totals"]["booking_value"]), (t, k["totals"])
    best = max(j["sources"], key=lambda s: s.get("bookings", s.get("converted", 0)))
    assert t["best_bookings"] == max(r["converted"] for r in k["rows"]), (t, k["rows"])
