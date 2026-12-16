"""Phase 3D JRN-352: official receipt numbers in API + PDF for payments recorded by browser check d3-s8 (tester booking BK-2627-3328)."""
import io
import re
import httpx

API = "http://localhost:8001/api"
PAYMENTS = {"e7099e72-b010-4e46-8b6d-e181c508c55c": (r"P5/2627/\d{5}", "₹6,00,000"),
            "c25a88d2-18ea-4673-bda4-482ebcfb1d17": (r"KKT/INV/2627/\d{5}", "₹4,04,000")}


def _text(pdf: bytes) -> str:
    try:
        import pypdf
        return "".join(p.extract_text() for p in pypdf.PdfReader(io.BytesIO(pdf)).pages)
    except ImportError:
        import fitz
        return "".join(p.get_text() for p in fitz.open(stream=pdf, filetype="pdf"))


def test_receipt_pdf_shows_official_number_with_rupee():
    tok = httpx.post(f"{API}/auth/login", json={"email": "admin@kkt.in", "password": "Kkt@12345"}).json()
    h = {"Authorization": f"Bearer {tok.get('access_token') or tok.get('token')}"}
    for pid, (rx, amt) in PAYMENTS.items():
        r = httpx.get(f"{API}/payments/{pid}/receipt.pdf", headers=h, timeout=60)
        assert r.status_code == 200
        t = _text(r.content)
        assert re.search(rx, t), t[:300]
        assert amt in t
