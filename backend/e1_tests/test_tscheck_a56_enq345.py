from _a56 import login, ok, classic, fy
def test_enq3_ties_and_seed():
    c = login("admin@kkt.in"); j = ok(c, "ENQ-3"); k = classic(c, "follow-ups")["totals"]["fu"]
    assert j["totals"]["overdue"] == k["Overdue"] and j["totals"]["due_today"] == k["Today"], (j["totals"], k)
    s = str(j["discipline"]) + str(j["due"]) + str(j.get("people"))
    assert all(t["ok"] for t in j["ties"])
    a, b = fy(c, "response-time"); jr = ok(c, "ENQ-3", from_date=a, to_date=b); kr = classic(c, "response-time")["totals"]
    assert jr["totals"]["median_h"] == kr["median_h"] and jr["totals"]["responded"] == kr["responded"], (jr["totals"], kr)
    assert j["totals"]["late"] >= 1 and j["totals"]["on_time"] >= 1
def test_enq4_visits_tie():
    c = login("admin@kkt.in"); a, b = fy(c, "visit-conversion")
    j = ok(c, "ENQ-4", from_date=a, to_date=b); k = classic(c, "visit-conversion")["totals"]
    for x in ("completed", "no_show", "converted", "conversion_pct"): assert j["totals"][x] == k[x], (x, j["totals"], k)
    names = str(ok(c, "ENQ-4")["visits"])
    assert "tscheck-a5 Visited" in names and "tscheck-a5 No-show" in names
def test_enq5_pipeline_tie():
    c = login("admin@kkt.in"); j = ok(c, "ENQ-5"); k = classic(c, "team-pipeline")["totals"]
    assert j["totals"]["open"] == k["open"] and j["totals"]["booked"] == k["converted"] and j["totals"]["lost"] == k["lost"], (j["totals"], k)
    assert any(r["reason"] == "Budget mismatch" for r in j["reasons"])
    assert "Pipeline value (stated budgets)" in str(j)
    ag = classic(c, "lead-ageing")["totals"]
    assert j["totals"]["idle_30"] == ag["idle_30"], (j["totals"], ag)
