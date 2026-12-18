from _r1 import TA
def test_dues(api):
    j = api.post("/universal/reports/dues-list", json={"filters": {"towers": [TA]}}).json()
    assert j["code"] == "R1-DL"
    for g in j["groups"]:
        assert g["subtotal"] == sum(r["total_due"] for r in g["rows"])
        for r in g["rows"]:
            assert {"phone","flat","total_agreement_value","bills_raised","total_due","days_overdue","last_payment","next_due_date","cash_dues","account_dues"} <= set(r)
            assert (r["customer_type"] == "Family") == g["family"]
    assert j["total"] == sum(g["subtotal"] for g in j["groups"])
    o = api.get("/reports/outstanding-v2", params={"block_id": TA})
    assert o.status_code == 200
