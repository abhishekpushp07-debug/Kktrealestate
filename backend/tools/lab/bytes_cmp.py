import importlib.util
import io
import os
import sys

import openpyxl
import pypdf
import requests

B = "http://localhost:8001/api"
t = requests.post(f"{B}/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]}).json()[
    "access_token"
]
h = {"Authorization": f"Bearer {t}"}


def load(path, name):
    sys.path.insert(0, "/app/backend")
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


new = load("/app/backend/reports_powerful/export.py", "exp_new")
old = load("/tmp/old/backend/reports_powerful/export.py", "exp_old")
skip = lambda s: s.startswith(("Filters:", "Page ")) or " Page " in s
for code in ["FIN-1", "FIN-2", "FIN-3", "FIN-4", "FIN-5"]:
    out = requests.post(f"{B}/powerful/fin/{code}", json={"filters": {}}, headers=h, timeout=120).json()
    xs = []
    for m, f in ((old, ""), (new, "Filters: none (all data)")):
        wb = openpyxl.load_workbook(io.BytesIO(m.xlsx(code, out, f) if f else m.xlsx(code, out)))
        xs.append(
            [
                (ws.title, [c for c in row if not (isinstance(c, str) and c.startswith("Filters:"))])
                for ws in wb
                for row in ws.iter_rows(values_only=True)
            ]
        )
    a = [r for r in xs[0] if r[1]]
    b = [r for r in xs[1] if r[1]]
    ps = []
    for m, f in ((old, None), (new, "Filters: none (all data)")):
        pdfb = m.pdf(code, out) if f is None else m.pdf(code, out, f)
        txt = "\n".join(p.extract_text() for p in pypdf.PdfReader(io.BytesIO(pdfb)).pages)
        ps.append([l for l in txt.splitlines() if not skip(l)])
    import collections

    hdr = lambda l, code=code: (
        l.startswith((code, "KKT Powerful")) or "·  As of" in l or "·  " in l or l.strip() in ("", "✓")
    )
    ca = collections.Counter(l for l in ps[0] if not hdr(l))
    cb = collections.Counter(l for l in ps[1] if not hdr(l))
    xa = [r for r in a if r[1] != [None, None] and r[1] != [None]]
    xb = [r for r in b if r[1] != [None, None] and r[1] != [None]]
    print(
        code,
        "EXCEL same bar filter row:",
        xa == xb,
        "| PDF same content bar filter/page/header lines (reflow only):",
        ca == cb,
        ca - cb,
        cb - ca,
    )
    print(
        code,
        "excel cells identical (bar filter row):",
        a == b,
        "| pdf text identical (bar filter + page lines):",
        ps[0] == ps[1],
        len(ps[0]),
        len(ps[1]),
    )
    import difflib

    if code in ("FIN-1", "FIN-3"):
        print("\n".join(list(difflib.unified_diff([str(r) for r in a], [str(r) for r in b], lineterm="", n=0))[:12]))
        print("\n".join(list(difflib.unified_diff(ps[0], ps[1], lineterm="", n=0))[:14]))
