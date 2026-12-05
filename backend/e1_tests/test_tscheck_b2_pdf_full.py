# ruff: noqa: F403, F405
from _b2 import *
import io


def _pages(p):
    try:
        from pypdf import PdfReader
    except ImportError:
        from PyPDF2 import PdfReader
    return [pg.extract_text() or "" for pg in PdfReader(io.BytesIO(p)).pages]


def test_unfiltered_pdf_every_page_numbered_no_p5():
    c = client(VIEW)
    p = wait_export(c, "pdf", {})
    assert p[:4] == b"%PDF"
    pages = _pages(p)
    n = len(pages)
    print("pages", n)
    for i, t in enumerate(pages, 1):
        assert re.search(rf"Page {i} of {n}", t), (i, t[:200])
        assert re.search(r"filter", t, re.I), (i, t[:200])
    full = " ".join(pages).replace("No-P5", "")
    assert not re.search(r"\bP5\b|\bCash\b", full), re.findall(r".{30}(?:P5|Cash).{30}", full)[:3]
