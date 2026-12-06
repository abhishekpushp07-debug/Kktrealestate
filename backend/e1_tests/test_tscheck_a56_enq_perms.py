from _a56 import login, pw, ok
def test_novisit_enq4_403_others_open():
    c = login("tscheck.novisit@kkt.in")
    assert pw(c, "ENQ-4").status_code == 403
    assert c.post("/powerful/enq/ENQ-4/export/pdf", json={"filters": {}}).status_code == 403
    assert c.post("/powerful/enq/ENQ-4/export/xlsx", json={"filters": {}}).status_code == 403
    d = c.post("/powerful/enq/ENQ-4/drill", json={"filters": {}}); assert d.status_code in (403, 422), d.status_code
    for n in (1, 2, 3, 5): assert pw(c, f"ENQ-{n}").status_code == 200, n
def test_headlines_equal_reports():
    c = login("admin@kkt.in"); h = c.get("/powerful/headlines"); assert h.status_code == 200
    s = h.text; cd = h.json()["cards"]
    assert cd["ENQ-1"]["value"] == ok(c, "ENQ-1")["totals"]["this_month"]
    assert cd["ENQ-3"]["value"] == ok(c, "ENQ-3")["totals"]["overdue"]
    assert cd["SAL-1"]["value"] == ok(c, "SAL-1")["totals"]["this_month"]
    assert cd["SAL-5"]["value"] == ok(c, "SAL-5")["totals"]["at_risk"]
    assert "Inquiries this month" in s and "Overdue follow-ups" in s and "Bookings this month" in s and "At risk" in s, s[:400]
