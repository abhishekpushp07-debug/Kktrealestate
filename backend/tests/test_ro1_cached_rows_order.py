"""RO1 (fixed by BW1): a PDF export no longer reorders cached report rows — after a PRJ-1 PDF export the cached rows
(drill) and a following Excel "Data" sheet keep the canonical order: the order of the same report on a twin cache entry
(the same rows under another filter key) that never had a PDF."""

import io
from datetime import date

import requests
from openpyxl import load_workbook

from tests.conftest import BASE

API = f"{BASE}/api"


def _post(h, path, f):
    body = {"filters": f, **({"by": "cube", "id": path[7:]} if path.startswith("/drill:") else {})}
    r = requests.post(f"{API}/powerful/prj/PRJ-1{path.split(':')[0]}", json=body, headers=h, timeout=300)
    assert r.status_code == 200, r.text[:200]
    return r


def _state(h, f, facts):
    return {x["id"]: _post(h, f"/drill:{x['id']}", f).json()["rows"] for x in facts}


def _data(x) -> list:
    return list(load_workbook(io.BytesIO(x.content))["Data"].iter_rows(values_only=True))


def test_a_prj1_pdf_export_keeps_the_cached_rows_and_the_excel_in_order(admin_headers):
    day = date.today().isoformat()
    pids = sorted(p["id"] for p in requests.get(f"{API}/projects", headers=admin_headers, timeout=60).json()["items"])
    canon_f, twin_f = {"as_of": day}, {"as_of": day, "projects": pids}  # same rows, two cache entries no test builds
    facts = _post(admin_headers, "", canon_f).json()["facts"]
    canon, canon_x = _state(admin_headers, canon_f, facts), _data(_post(admin_headers, "/export/xlsx", canon_f))
    assert len(canon_x) > 2, "PRJ-1 needs at least two rows on the test data"
    _post(admin_headers, "", twin_f)
    assert _state(admin_headers, twin_f, facts) == canon  # the twin entry: the same rows in the same order
    _post(admin_headers, "/export/pdf", twin_f)
    assert _state(admin_headers, twin_f, facts) == canon
    assert _data(_post(admin_headers, "/export/xlsx", twin_f)) == canon_x
