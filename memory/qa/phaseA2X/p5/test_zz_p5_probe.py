import io
import json
import os
import re

import requests
from openpyxl import load_workbook

from tests.conftest import BASE, TEST_PASSWORD, session_token

OUT = os.environ.get("P5_PROBE_OUT", "/root/a2x/p5/probe.json")


def test_zz_p5_probe():
    h = {"Authorization": f"Bearer {session_token('accounts.ao@kkt.in', TEST_PASSWORD)}"}
    out = {}
    for code in ("INV-2", "INV-3", "INV-4", "INV-5"):
        x = requests.post(f"{BASE}/api/powerful/inv/{code}/export/xlsx", json={"filters": {}}, headers=h, timeout=300)
        wb = load_workbook(io.BytesIO(x.content))
        hits = []
        for si, ws in enumerate(wb):
            for ri, row in enumerate(ws.iter_rows(values_only=True), 1):
                for ci, c in enumerate(row, 1):
                    if c is not None and re.search(r"(?i)\bp5\b|cash|realised ₹|discount", str(c)):
                        hits.append({"sheet": ws.title, "row": ri, "col": ci, "text": str(c),
                                     "in_test_scope": ri <= 3 or (si == 0 and ci == 1),
                                     "exact_flat": bool(re.fullmatch(r"P\d+", str(c)))})
        out[code] = {"status": x.status_code, "sheets": wb.sheetnames, "hits": hits}
    json.dump(out, open(OUT, "w"), indent=1)
