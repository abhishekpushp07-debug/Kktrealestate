from _a2 import login, cus, walk, PAN_RE, AADHAAR_RE
ITEMS = ["KYC verified", "PAN files", "Aadhaar files", "Aadhaar Card", "Agreement to Sale", "Booking Form", "PAN Card", "Passport Photo"]
def test_cus4_readiness():
    c = login("admin@kkt.in")
    d = cus(c, "CUS-4")
    assert all(i in d["items_list"] for i in ITEMS), d["items_list"]
    h = [r for r in d["rows"] if r["booking"] == "BK-2627-3290"]
    assert h and h[0]["customer"] == "Hema Sinha" and h[0]["flat"] == "C-904" and h[0]["complete_pct"] == 100 and h[0]["complete"]
    for r in d["rows"]:
        assert set(r["checks"].values()) <= {"✓", "✗"}
        assert r["present"] == sum(v == "✓" for v in r["checks"].values()) and r["required"] == len(r["checks"])
        assert r["complete_pct"] == round(100 * r["present"] / r["required"]) or abs(r["complete_pct"] - 100 * r["present"] / r["required"]) < 1
def test_no_full_pan_or_aadhaar_in_cus():
    c = login("admin@kkt.in")
    bad = []
    for code in ("CUS-1", "CUS-2", "CUS-3", "CUS-4", "CUS-5"):
        for p, s in walk(cus(c, code)):
            if "phone" in p.lower(): continue
            if PAN_RE.search(s) or AADHAAR_RE.search(s): bad.append((code, p, s[:40]))
    assert not bad, bad[:5]
def test_cus5_rows_and_classic_ties():
    c = login("admin@kkt.in")
    d = cus(c, "CUS-5"); t = d["totals"]
    cl = c.get("/reports/v3/cancelled-customers", params={"page_size": 500}).json()["rows"]
    can = [x for x in cl if x["kind"] == "Cancelled"]
    assert t["cancellations"] == len(can) == len(d["cancellations"])
    assert t["refunds_owed"] == sum(x["refund_pending"] for x in can)
    assert t["refunds_paid"] == sum(x["refund_paid"] for x in can)
    assert t["forfeited"] == sum(x["forfeit"] for x in can)
    assert t["transfers"] == sum(x["kind"] == "Transferred" for x in cl) == len(d["transfers"])
    wr = c.get("/reports/waiver-register", params={"from_date": "2000-01-01", "to_date": d["as_of"]}).json()
    assert t["waivers"] == wr["totals"]["approved_paise"]
    for x in d["cancellations"]:
        assert all(k in x for k in ("date", "reason", "deal", "received", "forfeited", "refund_owed", "refund_paid", "by")), x
    assert any(x["refund_owed"] > 0 for x in d["cancellations"]) and any(x["refund_paid"] > 0 for x in d["cancellations"])
    assert all(r["approved_by"] for r in d["refunds"])
    assert all(x["label"] == "Flat transfer (same customer)" and " → " in x["move"] for x in d["transfers"])
    assert all(w["number"].startswith("WV-") and w["cn"] and w["requested_by"] and w["approved_by"] for w in d["waivers"])
