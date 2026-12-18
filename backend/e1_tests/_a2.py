import io, re
from conftest import login
SGH = "8e4ef80c-0ce8-4fe6-8c46-7b552afe0d8a"
NO_PROMISE = "Promise dates are not recorded yet"
def cus(c, code, **f):
    r = c.post(f"/powerful/cus/{code}", json={"filters": f}); assert r.status_code == 200, (code, r.status_code, r.text[:300]); return r.json()
def fin(c, code, **f):
    r = c.post(f"/powerful/fin/{code}", json={"filters": f}); assert r.status_code == 200, (code, r.status_code, r.text[:300]); return r.json()
def cdrill(c, code, by, id=None, **f):
    r = c.post(f"/powerful/cus/{code}/drill", json={"by": by, "id": id, "filters": f}); assert r.status_code == 200, (code, by, r.status_code, r.text[:300]); return r.json()
def export(c, code, fmt, **f):
    r = c.post(f"/powerful/cus/{code}/export/{fmt}", json={"filters": f}, timeout=180); return r
def pdf_pages(b):
    from pypdf import PdfReader
    return [p.extract_text() or "" for p in PdfReader(io.BytesIO(b)).pages]
def xlsx_cells(b):
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(b))
    return wb, [str(v) for ws in wb.worksheets for row in ws.iter_rows(values_only=True) for v in row if v is not None]
P5_RE = re.compile(r"\bP5\b|\bCash\b|\bCounter\b|cash_|p5_|\"p5\"", re.I)
PAN_RE = re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b")
AADHAAR_RE = re.compile(r"(?<!\d)\d{4}\s?\d{4}\s?\d{4}(?!\d)")
def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from walk(k, path + "/k"); yield from walk(v, path + "/" + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from walk(v, f"{path}[{i}]")
    elif isinstance(o, str): yield path, o
