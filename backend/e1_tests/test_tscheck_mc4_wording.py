"""JRN-580: Standard English wording in the new tscheck company — JSON labels, receipt PDF, day book, Powerful export."""
import io, re, sys, json
from datetime import date
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _mc4 import company, setup, book, items, DB  # noqa: E402

BAD = re.compile(r"\bP5\b|Roznamcha|\bCounter\b|\bKKT\b")


def _clean(text, where):
    m = BAD.findall(text)
    assert not m, f"{where}: forbidden {set(m)} in {text[:200]}"


def test_receipt_daybook_powerful_wording():
    c, a = company()
    plan, proj, custs = setup(a, c["cid"])
    me = a.call("GET", "/auth/me")
    _clean(json.dumps(me), "/auth/me")
    b = book(a, plan, proj, custs[1], choice="ignore")
    assert b, "booking failed"
    modes = {m["code"]: m for m in items(a.call("GET", "/master/payment-modes"))}
    p = a.call("POST", "/payments", {"booking_id": b["id"], "amount": 10000, "payment_date": str(date.today()),
                                     "payment_mode_id": modes["CASH"]["id"], "payment_category": "Cash"})
    assert p, "cash receipt failed"
    rec = a.call("GET", f"/payments/{p['id']}/receipt")
    num = json.dumps(rec)
    _clean(num, "receipt json")
    assert "/CR/" in num, num[:300]
    pdf = a.call("GET", f"/payments/{p['id']}/receipt.pdf")
    from pypdf import PdfReader
    txt = "\n".join(pg.extract_text() or "" for pg in PdfReader(io.BytesIO(pdf)).pages)
    _clean(txt, "receipt pdf")
    assert "Cash" in txt and c["name"] in txt.replace("\n", " "), txt[:400]
    day = a.call("GET", "/roznamcha", date=str(date.today()))
    _clean(json.dumps(day), "day book json")
    fin = a.call("POST", "/powerful/fin/FIN-1", {})
    assert fin is not None
    _clean(json.dumps(fin), "FIN-1 json")
    bk = a.call("GET", f"/bookings/{b['id']}")
    _clean(json.dumps(bk), "booking json")


def test_powerful_excel_and_pdf_wording():
    c, a = company()
    from openpyxl import load_workbook
    from pypdf import PdfReader
    for code in ("FIN-1", "FIN-2"):
        x = a.call("POST", f"/powerful/fin/{code}/export/xlsx", {})
        assert x and x[:2] == b"PK", f"{code} xlsx not returned"
        wb = load_workbook(io.BytesIO(x))
        cells = " ".join(str(v) for ws in wb.worksheets for row in ws.iter_rows(values_only=True) for v in row if v)
        _clean(cells + " " + " ".join(wb.sheetnames), f"{code} xlsx")
        p = a.call("POST", f"/powerful/fin/{code}/export/pdf", {})
        assert p and p[:4] == b"%PDF", f"{code} pdf not returned"
        txt = "\n".join(pg.extract_text() or "" for pg in PdfReader(io.BytesIO(p)).pages)
        _clean(txt, f"{code} pdf")
