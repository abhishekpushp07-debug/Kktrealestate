import io, re, time
from pypdf import PdfReader
from openpyxl import load_workbook
from conftest import login
CASES = [("admin@kkt.in", "FIN-1"), ("admin@kkt.in", "FIN-4"), ("accounts.ao@kkt.in", "FIN-2")]
def _get(c, code, fmt):
    t = time.time(); r = c.post(f"/powerful/fin/{code}/export/{fmt}", json={"filters": {}})
    assert r.status_code == 200, r.text[:300]; return r.content, time.time() - t
MISS = []
def test_exports_open_and_match():
    for who, code in CASES:
        c = login(who)
        scr = c.post(f"/powerful/fin/{code}", json={"filters": {}}).json()
        pdf, _ = _get(c, code, "pdf"); pdf2, dt = _get(c, code, "pdf")
        assert dt < 1.0, (code, "repeat pdf", dt)
        txt = "\n".join(p.extract_text() for p in PdfReader(io.BytesIO(pdf)).pages)
        assert "₹" in txt
        if not re.search(r"[Pp]age \d+ of \d+", txt): MISS.append((code, "no 'Page x of y' footer"))
        assert "Ties to ledger" in txt or "ties" in txt.lower(), txt[:500]
        assert scr["insights"][0][:25] in txt.replace("\n", " "), (code, scr["insights"][0])
        x, _ = _get(c, code, "xlsx"); x2, dt = _get(c, code, "xlsx"); assert dt < 1.0
        wb = load_workbook(io.BytesIO(x)); assert wb.sheetnames[0] == "Summary" and len(wb.sheetnames) > 1, wb.sheetnames
        cells = [v for ws in wb for row in ws.iter_rows(values_only=True) for v in row if v is not None]
        fmts = {cl.number_format for ws in wb for row in ws.iter_rows() for cl in row}
        assert any("₹" in f for f in fmts), fmts
        due_key = {"FIN-1": "due", "FIN-4": "gst", "FIN-2": "collected"}[code]
        want = scr["totals"][due_key] / 100
        assert any(isinstance(v, (int, float)) and abs(v - want) < 0.01 for v in cells), (code, want)
        print(code, wb.sheetnames, "Ties to ledger ✓" in txt)
        if who.startswith("accounts"):
            blob = (txt + " ".join(map(str, cells)) + " ".join(wb.sheetnames)).lower()
            for w in ("p5", "cash", "counter"):
                assert w not in blob, (code, w)

def test_pdf_shows_filters_and_page_of():
    c = login("admin@kkt.in"); f = {"projects": ["8e4ef80c-0ce8-4fe6-8c46-7b552afe0d8a"]}
    r = c.post("/powerful/fin/FIN-1/export/pdf", json={"filters": f}); assert r.status_code == 200
    txt = "\n".join(p.extract_text() for p in PdfReader(io.BytesIO(r.content)).pages)
    assert re.search(r"[Pp]age \d+ of \d+", txt), "PDF footer has only 'Page N', no 'of y'"
    assert re.search(r"[Ff]ilter", txt) and "Shree Ganesh Heights" in txt.split("TOTAL DEAL")[0], "applied filters not printed in PDF header: " + txt[:200]
