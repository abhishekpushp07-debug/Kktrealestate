"""RO1 (fixed by BW1): a PDF export no longer reorders cached report rows — after a PRJ-1 PDF export the cached screen
rows and a following Excel "Data" sheet keep the canonical (fresh-process) order."""

import io
from datetime import date

import requests
from openpyxl import load_workbook

from tests.conftest import BASE

API = f"{BASE}/api"


def _post(h, path, f):
    return requests.post(f"{API}/powerful/prj/PRJ-1{path}", json={"filters": f}, headers=h, timeout=300)


def test_a_prj1_pdf_export_keeps_the_cached_rows_and_the_excel_in_order(admin_headers):
    f = {"as_of": date.today().isoformat()}  # a cache entry no other test builds: this first run is the canonical order
    first = _post(admin_headers, "", f)
    assert first.status_code == 200, first.text
    canon = [(i.get("tower_id"), (i.get("_d") or {}).get("title")) for i in first.json()["items"]]
    assert len(canon) > 1, "PRJ-1 needs at least two rows on the test data"
    assert _post(admin_headers, "/export/pdf", f).status_code == 200
    again = [(i.get("tower_id"), (i.get("_d") or {}).get("title")) for i in _post(admin_headers, "", f).json()["items"]]
    assert again == canon
    x = _post(admin_headers, "/export/xlsx", f)
    assert x.status_code == 200
    ws = load_workbook(io.BytesIO(x.content))["Data"]
    rows = list(ws.iter_rows(values_only=True))
    col = rows[0].index("tower_id")
    assert [r[col] for r in rows[1:]] == [t for t, _ in canon]
