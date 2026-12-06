def test_company_summary(api):
    j = api.post("/universal/reports/company-summary", json={"filters": {}}).json()
    assert all(t["ok"] for t in j["ties"]), j["ties"]
    rows = j["towers"]["rows"]; tot = j["towers"]["total"]
    for k, v in rows[0].items():
        if isinstance(v, (int, float)) and k != "progress_pct":
            assert sum(r[k] for r in rows) == tot[k], (k, sum(r[k] for r in rows), tot[k])
    assert isinstance(tot["progress_pct"], (int, float)), tot["progress_pct"]
    L = j["lines"]; assert L["Regular"]["total_due"] + L["Family"]["total_due"] == tot["total_due"]
    assert j["money_total"] == tot["received"] + sum(d["amount"] for d in j["disbursements"])

def test_company_summary_pdf_total_row(api):
    import io, pypdf
    from _r1 import book
    j, data, _ = book(api, {"preset": "company", "format": "pdf", "filters": {}}, limit=200)
    txt = "\n".join(p.extract_text() or "" for p in pypdf.PdfReader(io.BytesIO(data)).pages)
    i = txt.find("All projects\nAll towers\n"); assert i > 0, "no towers Total row in PDF"
    cells = txt[i:].split("\n")[2:12]
    tot = api.post("/universal/reports/company-summary", json={"filters": {}}).json()["towers"]["total"]
    assert cells[0] == str(tot["flats"]) and f"{tot['area_sqft']:,}".replace(",", "") == cells[4].replace(",", ""), cells
    assert not any(c.strip() == "—" for c in cells), cells
