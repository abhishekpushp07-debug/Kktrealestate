import io, re
from pypdf import PdfReader
from _r1 import book
TC = "21dca443-0913-4d8f-923f-c23959081b49"
def test_rohit_waiver_page(api):
    j, data, _ = book(api, {"preset": "customer", "format": "pdf", "filters": {"towers": [TC]}}, limit=240)
    pages = [p.extract_text() or "" for p in PdfReader(io.BytesIO(data)).pages]
    rp = [t for t in pages if "BK-2627-3255" in t and "Rohit" in t and "Booking" in t]
    assert rp, "no Rohit page"
    t = "\n".join(rp)
    print(t[:3000])
    assert "+91 98350 11221" in t, "phone format"
    assert re.search(r"waived", t, re.I), "waiver not shown"
    assert "25,000" in t
    assert "not money received" in t.lower(), "credit note not labelled 'waived, not money received'"
    assert "CN-2627-0067" in t
    # Regular before Family
    all_t = "\n".join(pages); fi = all_t.find("Family")
