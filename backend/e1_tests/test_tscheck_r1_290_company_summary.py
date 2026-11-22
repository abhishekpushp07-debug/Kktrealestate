from _r1 import run
def test_company_summary(api):
    j = api.post("/universal/reports/company-summary", json={"filters": {}}).json()
    assert all(t["ok"] for t in j["ties"]), j["ties"]
    rows = j["towers"]["rows"]; tot = j["towers"]["total"]
    need = {"sold_regular","sold_family","remaining","area_sqft","total_deal_value","bills_raised","cash_received","account_self","home_loan","total_due","advance_total"}
    assert need <= set(rows[0]), set(rows[0])
    for k in ("total_due","received","bills_raised","area_sqft"):
        assert sum(r[k] for r in rows) == tot[k], k
    L = j["lines"]; assert L["Regular"]["total_due"] + L["Family"]["total_due"] == tot["total_due"]
    assert any(d["tower"] == "General" for d in j["disbursements"])
    assert j["money_total"] == tot["received"] + sum(d["amount"] for d in j["disbursements"])
