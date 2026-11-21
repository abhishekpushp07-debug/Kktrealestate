import io, re
from _h3j import admin, find_booking  # noqa: F401


def _pdf_text(b):
    import pypdf
    return "\n".join(p.extract_text() or "" for p in pypdf.PdfReader(io.BytesIO(b)).pages)


def _xlsx_text(b):
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(b), read_only=True)
    return "\n".join(str(v) for ws in wb for row in ws.iter_rows(values_only=True) for v in row if v is not None)


def test_no_cash_in_documents_and_exports():
    c = admin(); amit = find_booking(c, "Amit Kumar Sinha", "A-604"); bid = amit["id"]
    found = {}
    modes = c.get("/master/payment-modes").json()["items"]
    assert "P5 mode" in [m["name"] for m in modes]
    found["payment modes"] = [m["name"] for m in modes if re.search("cash", m["name"], re.I)]
    pays = c.get("/payments", params={"booking_id": bid, "limit": 5}).json()["items"]
    r = c.get(f"/payments/{pays[0]['id']}/receipt.pdf"); assert r.status_code == 200
    docs = {"receipt": _pdf_text(r.content)}
    r = c.get(f"/bookings/{bid}/cost-sheet.pdf"); assert r.status_code == 200; docs["cost sheet"] = _pdf_text(r.content)
    dm = c.get(f"/bookings/{bid}").json()["demands"][0]["id"]
    r = c.get(f"/bookings/{bid}/demands/{dm}/letter.pdf"); assert r.status_code == 200; docs["demand letter"] = _pdf_text(r.content)
    r = c.get("/reports/v3/booking-register/export.xlsx"); assert r.status_code == 200; docs["booking register xlsx"] = _xlsx_text(r.content)
    r = c.get("/reports/v3/cash-vs-account/export.xlsx"); assert r.status_code == 200; docs["p5 vs account xlsx"] = _xlsx_text(r.content)
    r = c.get("/bookings", params={"format": "csv"}); docs["bookings csv"] = r.text if r.status_code == 200 else ""
    for k, t in docs.items():
        hits = [t[max(0, m.start() - 30): m.end() + 30].replace("\n", " ") for m in re.finditer("cash", t, re.I)]
        if hits: found[k] = hits[:3]
    found = {k: v for k, v in found.items() if v}
    assert not found, found


def test_roznamcha_and_report_titles_say_p5():
    c = admin()
    titles = json.dumps(c.get("/reports/v3").json())
    assert "P5 mode vs Account" in titles
    t = [m.group(0) for m in re.finditer(r'"(title|label|name|purpose)": "[^"]*[Cc]ash[^"]*"', titles)]
    assert not t, t


import json
