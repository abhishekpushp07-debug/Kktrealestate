import re
from _a2 import login, cus, export, pdf_pages, xlsx_cells
def test_cus1_statement_book_pdf():
    c = login("admin@kkt.in")
    d = cus(c, "CUS-1", customer_type=["Regular", "Family"])
    r = export(c, "CUS-1", "pdf", customer_type=["Regular", "Family"])
    assert r.status_code == 200 and r.content[:4] == b"%PDF", (r.status_code, r.text[:200])  # 79 < 150 -> direct
    pages = pdf_pages(r.content); n = len(pages)
    assert n > 79, n
    assert re.search(r"contents", pages[0] + pages[1], re.I)
    for i, p in enumerate(pages):
        assert f"Page {i+1} of {n}" in p, (i, p[-200:])
        assert re.search(r"Customer type|Regular", p), ("filter line missing", i)
    body = "\n".join(pages)
    for x in d["customers"][:5] + [x for x in d["customers"] if x["customer_type"] == "Family"]:
        assert x["customer"] in body
def test_cus1_background_job_202():
    c = login("admin@kkt.in")
    r = c.post("/powerful/cus/CUS-1/export/pdf", params={"background": "true"}, json={"filters": {}}, timeout=120)
    assert r.status_code == 202, (r.status_code, r.text[:200])
    assert r.json().get("id") or r.json().get("book_id"), r.text[:200]
def test_cus2_to_5_pdf_and_excel():
    c = login("admin@kkt.in"); nodata = []
    for code in ("CUS-1", "CUS-2", "CUS-3", "CUS-4", "CUS-5"):
        if code != "CUS-1":
            p = export(c, code, "pdf", projects=["8e4ef80c-0ce8-4fe6-8c46-7b552afe0d8a"])
            assert p.status_code == 200 and p.content[:4] == b"%PDF", (code, p.status_code)
            pages = pdf_pages(p.content)
            for i, t in enumerate(pages):
                assert f"Page {i+1} of {len(pages)}" in t, (code, i)
                assert "Shree Ganesh" in t, (code, i, "filter line")
        x = export(c, code, "xlsx")
        assert x.status_code == 200, (code, x.status_code)
        wb, cells = xlsx_cells(x.content)
        names = wb.sheetnames
        if not any(s.lower() == "data" for s in names): nodata.append((code, names))
        assert any(ws.freeze_panes for ws in wb.worksheets), (code, "no frozen headers")
        assert "·" in cells[0] and code in cells[0], (code, cells[:2])  # crown title row
    assert not nodata, ("journeys: 'a sheet per table plus Data' — no Data sheet", nodata)
