from _a2 import login, cus, cdrill, NO_PROMISE
def band(p): return "A" if p >= 90 else "B" if p >= 75 else "C" if p >= 60 else "D" if p >= 40 else "E"
def test_cus2_scores_classic_and_drill():
    c = login("admin@kkt.in")
    d = cus(c, "CUS-2")
    cl = {x["customer_id"]: x for x in c.get("/reports/v3/payment-behaviour", params={"page_size": 500}).json()["rows"]}
    for x in d["customers"]:
        if x["bills_due"]:
            assert x["score"] == band(x["on_time_pct"]), x
            if x["customer_id"] in cl: assert x["on_time_pct"] == cl[x["customer_id"]]["on_time_pct"], x["customer"]
        else:
            assert x["score"] in (None, "Nothing due yet", "none") or x["on_time_pct"] is None, x
    assert d["totals"]["broken_promises"] == NO_PROMISE
    for b in d["bands"]:
        dr = cdrill(c, "CUS-2", "score", b["score"])
        want = {x["customer_id"] for x in d["customers"] if x["score"] == b["score"]}
        assert {r["customer_id"] for r in dr["rows"]} == want and dr["count"] == b["n"], b
def test_cus3_promises_tab_and_missed_promises():
    c = login("admin@kkt.in")
    d = cus(c, "CUS-3")
    assert d["totals"]["missed_promises"] == NO_PROMISE
    p = [x for x in d["promises"] if x["booking"] == "BK-2627-3247"]
    assert p and p[0]["customer"] == "Vikash Jha" and p[0]["flat"] == "B-601" and p[0]["promise_note"], d["promises"]
