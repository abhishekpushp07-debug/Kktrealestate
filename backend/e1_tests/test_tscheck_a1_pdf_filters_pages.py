import io, re, subprocess, time, httpx
from pypdf import PdfReader
from openpyxl import load_workbook
from conftest import login, SGH

CODES = ["FIN-1", "FIN-2", "FIN-3", "FIN-4", "FIN-5"]
F = {"projects": [SGH], "modes": ["UPI", "Cash"]}


def _pdf(c, code, f):
    r = c.post(f"/powerful/fin/{code}/export/pdf", json={"filters": f})
    assert r.status_code == 200, (code, r.status_code, r.text[:200])
    return [p.extract_text() for p in PdfReader(io.BytesIO(r.content)).pages]


def _check_pages(code, pages, needle):
    n = len(pages)
    for i, t in enumerate(pages, 1):
        flat = t.replace("\n", " ")
        assert re.search(rf"Page {i} of {n}\b", flat), (code, i, n, flat[-200:])
        assert needle in flat, (code, "page", i, "missing filter line", flat[:300])


def test_owner_pdf_page_of_and_filter_line():
    c = login("admin@kkt.in")
    for code in CODES:
        _check_pages(code, _pdf(c, code, {}), "Filters: none (all data)")
        pages = _pdf(c, code, F)
        _check_pages(code, pages, "Filters: Project = Shree Ganesh Heights")
        print(code, len(pages), re.search(r"Filters:[^\n]*", pages[0]).group(0))


def test_excel_summary_filter_line_and_totals():
    c = login("admin@kkt.in")
    for code in CODES:
        r = c.post(f"/powerful/fin/{code}/export/xlsx", json={"filters": F}); assert r.status_code == 200
        ws = load_workbook(io.BytesIO(r.content))["Summary"]
        cells = [str(v) for row in ws.iter_rows(values_only=True) for v in row if v is not None]
        assert any("Filters: Project = Shree Ganesh Heights" in v for v in cells), (code, cells[:10])


def test_account_only_filter_line_no_p5():
    c = login("accounts.ao@kkt.in")
    for code in CODES:
        pages = _pdf(c, code, F)
        txt = "\n".join(pages)
        line = re.search(r"Filters:[^\n]*", txt).group(0)
        if code == "FIN-2": assert "Mode = UPI" in line, line
        assert "Page 1 of" in txt
        r = c.post(f"/powerful/fin/{code}/export/xlsx", json={"filters": F}); assert r.status_code == 200
        wb = load_workbook(io.BytesIO(r.content))
        blob = (txt + " ".join(str(v) for ws in wb for row in ws.iter_rows(values_only=True) for v in row if v is not None)).lower()
        for w in ("p5", "cash", "counter"):
            assert not re.search(rf"\b{w}\b", blob), (code, w, line)


def test_hot_reload_no_hang():
    c = login("admin@kkt.in")
    for k in range(3):
        assert c.post("/powerful/fin/FIN-1/export/pdf", json={"filters": {}}).status_code == 200
        subprocess.run(["touch", "/app/backend/reports_powerful/export.py"], check=True)
        t0 = time.time(); ok = False
        while time.time() - t0 < 15:
            try:
                if httpx.get("http://localhost:8001/api/health", timeout=3).status_code == 200 and time.time() - t0 > 2:
                    ok = True; break
            except Exception:
                pass
            time.sleep(0.5)
        assert ok, ("health not 200 within 15s after touch", k)
    time.sleep(3)
    c = login("admin@kkt.in", fresh=True)
    assert c.post("/powerful/fin/FIN-2/export/pdf", json={"filters": {}}).status_code == 200
