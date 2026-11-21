"""3J v2 REQ-441 / Q-68 (rendered): no visible "cash" word in report JSON, exports (CSV / Excel), PDFs or payment methods."""

import io
import re

import pytest
import requests

from tests.conftest import BASE

WORD = re.compile(r"\bcash\b", re.I)
# stored values / ids the screens map to labels themselves (labels only — REQ-441 keeps stored values unchanged)
VALUE_KEYS = {
    "category",
    "bucket",
    "share",
    "payment_category",
    "code",
    "key",
    "payment_mode_code",
    "mode",
    "kind",
    "type",
    "id",
    "href",
    "url",
    "path",
    "route",
    "field",
    "value",
    "shares",
    "books",
    "book_key",
    "slug",
    "event",
    "source",
    "parent_code",
    "tone",
    "legacy",
}


def _hits(obj, path="", out=None):
    out = [] if out is None else out
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in VALUE_KEYS or k.endswith(("_code", "_key", "_id")):
                continue
            _hits(v, f"{path}.{k}", out)
    elif isinstance(obj, list):
        if len(obj) == 2 and all(isinstance(x, str) for x in obj):  # [value, label] option pairs: only the label shows
            _hits(obj[1], f"{path}[1]", out)
        else:
            for i, v in enumerate(obj[:400]):
                _hits(v, f"{path}[{i}]", out)
    elif isinstance(obj, str) and WORD.search(obj):
        out.append(f"{path}: {obj[:80]}")
    return out


def _get(url, h, **kw):
    r = requests.get(f"{BASE}{url}", headers=h, timeout=120, **kw)
    assert r.status_code == 200, (url, r.status_code, r.text[:200])
    return r


def _pdf_text(b: bytes) -> str:
    from pypdf import PdfReader

    return "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(b)).pages)


def _xlsx_text(b: bytes) -> str:
    from openpyxl import load_workbook

    wb = load_workbook(io.BytesIO(b), read_only=True)
    return "\n".join(
        str(c) for ws in wb.worksheets for row in ws.iter_rows(values_only=True) for c in row if c is not None
    ) + "\n".join(wb.sheetnames)


@pytest.fixture(scope="module")
def hub(admin_headers):
    return _get("/api/reports/v3", admin_headers).json()


def _v3_keys(hub):
    keys = []

    def walk(o):
        if isinstance(o, dict):
            if o.get("live") and o.get("key"):
                keys.append(o["key"])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(hub)
    return sorted(set(keys))


def test_report_hub_and_catalogue_have_no_cash_word(admin_headers, hub):
    bad = _hits(hub, "hub") + _hits(_get("/api/reports", admin_headers).json(), "catalogue")
    assert not bad, bad


def test_every_report_screen_has_no_cash_word(admin_headers, hub):
    bad = []
    for k in _v3_keys(hub):
        r = requests.get(f"{BASE}/api/reports/v3/{k}", headers=admin_headers, timeout=120)
        if r.status_code == 200:
            bad += _hits(r.json(), k)
    for r in _get("/api/reports", admin_headers).json()["items"]:
        x = requests.get(f"{BASE}/api/reports/{r['key']}", headers=admin_headers, timeout=120)
        if x.status_code == 200 and "json" in x.headers.get("content-type", ""):
            bad += _hits(x.json(), r["key"])
    assert not bad, bad[:40]


def test_every_report_export_has_no_cash_word(admin_headers, hub):
    bad = []
    for k in _v3_keys(hub):
        for fmt, read in (("xlsx", _xlsx_text), ("pdf", _pdf_text)):
            r = requests.get(f"{BASE}/api/reports/v3/{k}/export.{fmt}", headers=admin_headers, timeout=180)
            if r.status_code != 200:
                continue
            for ln in read(r.content).splitlines():
                if WORD.search(ln):
                    bad.append(f"{k}.{fmt}: {ln[:90]}")
    assert not bad, bad[:40]


def test_booking_documents_csv_and_payment_methods_have_no_cash_word(admin_headers, anchor_booking):
    bid, bad = anchor_booking["id"], []
    for u in ("statement.pdf", "cost-sheet.pdf", "allotment.pdf"):
        r = requests.get(f"{BASE}/api/bookings/{bid}/{u}", headers=admin_headers, timeout=120)
        if r.status_code == 200:
            bad += [f"{u}: {ln[:90]}" for ln in _pdf_text(r.content).splitlines() if WORD.search(ln)]
    pays = _get("/api/payments", admin_headers, params={"page_size": 20}).json()
    pays = pays["items"] if isinstance(pays, dict) else pays
    for p in [x for x in pays if x.get("status") == "Cleared"][:3]:
        r = requests.get(f"{BASE}/api/payments/{p['id']}/receipt.pdf", headers=admin_headers, timeout=120)
        if r.status_code == 200:
            bad += [f"receipt: {ln[:90]}" for ln in _pdf_text(r.content).splitlines() if WORD.search(ln)]
    for u in ("/api/bookings?format=csv", "/api/payments?format=csv"):
        r = requests.get(f"{BASE}{u}", headers=admin_headers, timeout=120)
        if r.status_code == 200:
            bad += [f"{u}: {ln[:90]}" for ln in r.text.splitlines() if WORD.search(ln)]
    modes = _get("/api/master/payment-modes", admin_headers).json()
    bad += _hits(modes, "payment-modes")
    assert not bad, bad[:40]


def test_error_messages_have_no_cash_word():
    from services.p5_label import p5, p5_json_bytes

    assert p5("Cash in hand on 2026-11-01 is only ₹10") == "P5 in hand on 2026-11-01 is only ₹10"
    assert p5("Cash vs Account split") == "P5 mode vs Account split"
    assert p5("Opening cash") == "Opening P5" and p5("Cash flow") == "Money flow"
    assert p5("cash_paise · Cashew") == "cash_paise · Cashew"
    raw = p5_json_bytes(b'{"category":"Cash","code":"CASH","name":"Cash","detail":"Cash in hand on x"}')
    assert raw == b'{"category":"Cash","code":"CASH","name":"P5 mode","detail":"P5 in hand on x"}'
