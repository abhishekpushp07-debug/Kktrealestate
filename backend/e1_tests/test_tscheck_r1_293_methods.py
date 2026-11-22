def test_methods(api):
    j = api.post("/universal/reports/method-analysis", json={"filters": {}}).json()
    assert j["code"] == "R1-PM"
    ms = {m["method"] for m in j["methods"]}
    assert any("loan" in m.lower() for m in ms), ms
    assert all(r.get("document") for r in j["receipts"]), "receipt without document number"
    # current FY only (Apr 2026 onward on preview)
    assert all(m["month"] >= "2026-04" for m in j["months"]), "months span before current FY: first=" + j["months"][0]["month"]
    blob = str(j).lower()
    for w in ("bounced", "pending"):
        assert w in blob, f"no cheque '{w}' breakdown; methods={sorted(ms)}"
    assert "project" in str(list(j.keys())) or any("project" in m for m in j["months"]), "no by-project split"
