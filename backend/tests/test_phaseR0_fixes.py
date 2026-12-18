"""R0 tester iteration 23 fixes: Elite document from every place (same bytes, portal too), ₹ really drawable,
company gaps printed (never omitted), reminder text in Indian grouping, lookup for payment lists."""

import io
import os
import re
import sys
import uuid
from datetime import date, timedelta

import requests
from pymongo import MongoClient
from pypdf import PdfReader

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from services.pdf import fmt_date  # noqa: E402
from tests.conftest import BASE  # noqa: E402
from tests.pdf_glyphs import drawable  # noqa: E402
from tests.test_phase3j_iter21 import _book_with_bill, _modes, _pay  # noqa: E402
from tests.test_phaseR0 import _account_pay, _get  # noqa: E402

API = f"{BASE}/api"
DB = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]


def _text(pdf: bytes) -> str:
    return "".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf)).pages)


def _portal():
    r = requests.post(f"{API}/portal/auth/login", json={"phone": "9431023456", "password": "Buyer@12345"}, timeout=30)
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_elite_document_same_bytes_from_staff_lookup_and_portal(admin_headers):
    h, ph = admin_headers, _portal()
    bk = requests.get(f"{API}/portal/bookings", headers=ph, timeout=30).json()
    bk = (bk.get("items") if isinstance(bk, dict) else bk)[0]
    pay = _account_pay(h, bk, _modes(h), 1_000)
    assert pay.status_code in (200, 201), pay.text
    pid = pay.json()["id"]
    look = _get(h, "/doc-series/lookup", params={"ids": f"{pid},nope"}).json()["items"]
    assert list(look) == [pid] and look[pid]["kind"] == "Tax invoice-cum-receipt"
    staff = _get(h, f"/payments/{pid}/document").content
    pl = requests.get(f"{API}/portal/bookings/{bk['id']}/payments", headers=ph, timeout=30).json()["items"]
    mine = next(p for p in pl if p["id"] == pid)
    assert mine["document"]["number"] == look[pid]["number"]
    portal = requests.get(f"{API}/portal/bookings/{bk['id']}/payments/{pid}/document.pdf", headers=ph, timeout=60)
    assert portal.status_code == 200 and portal.content == staff  # same bytes from every place
    other = requests.get(
        f"{API}/portal/bookings/{bk['id']}/payments/{uuid.uuid4()}/document.pdf", headers=ph, timeout=30
    )
    assert other.status_code == 404


def test_rupee_glyph_is_in_the_embedded_fonts(admin_headers):
    h = admin_headers
    bk = _book_with_bill(h)
    mo = _modes(h)
    bank = _account_pay(h, bk, mo, 2_000).json()["id"]
    p5 = _pay(h, bk, mo["CASH"], 1_000, allocation="auto").json()["id"]
    for path in (f"/payments/{bank}/document", f"/payments/{p5}/document", f"/payments/{bank}/receipt.pdf"):
        pdf = _get(h, path).content
        assert drawable(pdf), f"{path}: no embedded font draws ₹"  # glyph exists, not just the text
        assert "₹" in _text(pdf), f"{path}: ₹ lost in text extraction (ToUnicode)"


def test_missing_company_details_are_flagged_and_printed_not_omitted(admin_headers):
    h = admin_headers
    co = DB.companies.find_one({}, {"id": 1, "pan": 1})
    bk = _book_with_bill(h)
    pid = _account_pay(h, bk, _modes(h), 1_500).json()["id"]
    try:
        DB.companies.update_one({"id": co["id"]}, {"$unset": {"pan": ""}})
        assert "PAN" in _get(h, "/doc-series/company-check").json()["missing"]
        assert "PAN: not set" in _text(_get(h, f"/payments/{pid}/document").content)
        DB.companies.update_one({"id": co["id"]}, {"$set": {"pan": "DEMOK1234X"}})
        assert "PAN" not in _get(h, "/doc-series/company-check").json()["missing"]
        t = _text(_get(h, f"/payments/{pid}/document").content)
        assert "PAN DEMOK1234X" in t and "PAN: not set" not in t
    finally:
        DB.companies.update_one({"id": co["id"]}, {"$set": {"pan": co.get("pan") or "DEMOK1234X"}})


def test_reminder_text_uses_indian_grouping_and_day_month_year(admin_headers):
    h = admin_headers
    due = date.today() + timedelta(days=2)
    body = {"bank": "Bank of Baroda", "account_no": f"RT{uuid.uuid4().hex[:6]}", "sanction_amount": 2_00_00_000,
            "sanction_date": date.today().isoformat(), "interest_pa": 9, "tenure_months": 12,
            "repayment_type": "EMI", "first_due_date": due.isoformat()}  # fmt: skip
    loan = requests.post(f"{API}/project-loans", json=body, headers=h, timeout=30)
    assert loan.status_code == 201, loan.text
    row = next(x for x in _get(h, "/project-loans/reminders/home").json()["items"] if x["loan_id"] == loan.json()["id"])
    assert re.search(r"₹\d{1,2}(,\d\d)+,\d{3}\b", row["text"]), row["text"]  # ₹17,49,000 style
    assert fmt_date(due.isoformat()) in row["text"] and due.isoformat() not in row["text"], row["text"]
