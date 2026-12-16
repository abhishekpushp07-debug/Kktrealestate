import io, pypdf, pytest
from _h3j import admin
DOCS = {"KKT/INV/2627/00004": "KKT/2627/51372", "KKT/INV/2627/00003": "KKT/2627/51371",
        "KKT/INV/2627/00002": "KKT/2627/51368", "P5/2627/00001": "KKT/2627/51366"}

def _pdf(c, ref):
    p = c.get("/payments", params={"search": ref, "limit": 5, "include_inactive": True}).json()["items"][0]
    r = c.get(f"/payments/{p['id']}/document", params={"download": True}); assert r.status_code == 200
    rd = pypdf.PdfReader(io.BytesIO(r.content)); return p, len(rd.pages), rd.pages[0].extract_text()

@pytest.mark.parametrize("num", list(DOCS))
def test_doc_content(num):
    c = admin(); p, pages, t = _pdf(c, DOCS[num])
    assert pages == 1 and num in t
    low = t.lower()
    assert "cash" not in low and "null" not in low and "n/a" not in low, t
    assert "Verify" in t and "Rajesh Kumar" in t
    if "/INV/" in num:
        for w in ("GSTIN", "RERA", "PLACE OF SUPPLY", "995411", "CGST", "SGST", "Rupees", "BANK DETAILS", "TOTAL P5 MODE"):
            assert w in t, w
    else:
        assert "P5 mode" in t and "CGST" not in t and "P5 BALANCE" in t

def test_invoice_shows_pan():
    _, _, t = _pdf(admin(), DOCS["KKT/INV/2627/00004"])
    assert "PAN" in t, "company PAN not printed on tax invoice"

def test_reversed_keeps_number():
    _, _, t = _pdf(admin(), DOCS["KKT/INV/2627/00002"])
    assert "Cancelled — reversed on 22 Nov 2026" in t and "KKT/INV/2627/00002" in t
