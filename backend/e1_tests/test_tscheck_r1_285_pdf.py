import io, re, pypdf
from conftest import login
from _r1 import book
def test_pdf_book_all():
    c = login("admin@kkt.in")
    keys = [s["key"] for s in c.get("/universal/meta").json()["sections"]]
    j, data, secs = book(c, {"filters":{}, "sections":keys, "format":"pdf"})
    assert data[:4] == b"%PDF" and secs <= 60, secs
    p = pypdf.PdfReader(io.BytesIO(data)); n = len(p.pages)
    assert len(p.outline) >= 5, "no bookmarks"
    txt = [pg.extract_text() or "" for pg in p.pages]
    for i, t in enumerate(txt[1:], 2):
        assert t.strip(), f"empty page {i}"
        assert f"{i} of {n}" in t or f"{i} / {n}" in t, f"page {i} footer: {t[-200:]}"
        assert "Ties to ledger" in t, f"page {i} no ties"
    allt = "\n".join(txt)
    assert "₹" in allt
    assert not re.search(r"\bcash\b", allt, re.I), re.search(r".{40}\bcash\b.{40}", allt, re.I|re.S)
    assert not re.search(r"Balance due[^\n]*-₹|₹\s*-\d", allt)
