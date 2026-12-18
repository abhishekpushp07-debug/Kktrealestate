from _a56 import login, ok, pw, P5
def test_prj2_reconciling_named():
    c = login("admin@kkt.in"); j = ok(c, "PRJ-2")
    rec = j["reconciling"]; amt = {r["tower"]: r["amount"] for r in rec["rows"]}
    assert amt.get("Tower A") == 155139000 and amt.get("Tower B") == 258350000, amt
    assert rec["total"] == 413489000 and "₹41.35 L" in rec["text"] and "cancelled" in rec["text"].lower()
    txt = " ".join(d["term"] + " " + d["text"] for d in j["definitions"]).lower()
    assert "cancel" in txt, txt[:300]
    gap = c.get("/reports/v3/construction-vs-plan").json()["totals"]["demanded_paise"] - j["totals"]["billed"]
    assert gap == rec["total"], (gap, rec["total"])
def test_prj2_nop5_account_share():
    j = ok(login("tscheck.nop5@kkt.in"), "PRJ-2"); t = j["reconciling"]["total"]
    assert 160000000 < t < 170000000, t   # ~₹16.54 L
def test_prj1_prj4_nop5():
    c = login("tscheck.nop5@kkt.in")
    for code in ("PRJ-1", "PRJ-4"):
        r = pw(c, code); assert r.status_code == 200, (code, r.status_code)
        s = r.text
        if code == "PRJ-1": assert "Agreement value" in s, code
        assert not P5.search(s), (code, P5.search(s).group())
        assert "avg_rate" not in s and "Average rate" not in s, code
