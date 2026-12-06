"""MC4-a (REQ-1058…1061): the wording layer — Standard English map, KKT classic untouched, stored codes kept, PDFs and
Excel through the same layer, a Standard English company's new cash receipts never numbered "P5"."""

import io

import requests

from core import company_scope as cs
from services import wording as W
from services.p5_label import p5, p5_json_bytes
from tests.conftest import BASE, TEST_PASSWORD, session_token
from tests.test_mc2_company import _create, _h

API = f"{BASE}/api"


def _as(cid, wording, name, fn):
    W._CACHE[cid] = (1e18, wording, name)
    tok = cs.COMPANY.set(cid)
    try:
        return fn()
    finally:
        cs.COMPANY.reset(tok)
        W._CACHE.pop(cid, None)


def test_standard_map():
    s = lambda t: W.std(t, "Acme Homes")  # noqa: E731
    assert s("P5 mode vs Account") == "Cash vs Account"
    assert s("P5 receipt") == "Cash receipt" and s("P5 amount") == "Cash amount"
    assert s("P5 counter") == "Cash desk" and s("Counter") == "Cash desk"
    assert s("Roznamcha") == "Cash Day Book" and s("Day book — Roznamcha") == "Cash Day Book"
    assert s("KKT Constructions report") == "Acme Homes report" and s("KKT") == "Acme Homes"
    assert s("Account ₹10") == "Account ₹10" and s("cash in hand") == "cash in hand"


def test_classic_is_todays_words_and_standard_keeps_cash():
    assert p5("cash in hand") == "P5 in hand"  # KKT (no company in context): REQ-441 as today
    assert _as("co-std", W.STANDARD, "Acme", lambda: p5("cash in hand")) == "cash in hand"
    assert _as("co-std", W.STANDARD, "Acme", lambda: p5("P5 receipt · KKT")) == "Cash receipt · Acme"


def test_json_boundary_maps_shown_text_and_keeps_codes():
    raw = (b'{"label":"P5 receipt","paid_detail":"P5 mode \\u20b910 paid","document_number":"P5/2627/00001",'
           b'"payment_mode":"P5","options":[["p5","P5 mode"]],"used_by":["Roznamcha","Counter"]}')  # fmt: skip
    import orjson

    out = orjson.loads(_as("co-std", W.STANDARD, "Acme", lambda: p5_json_bytes(raw)))
    assert out["label"] == "Cash receipt" and out["paid_detail"] == "Cash ₹10 paid"
    assert out["document_number"] == "P5/2627/00001" and out["payment_mode"] == "P5"  # stored codes (REQ-1060)
    assert out["options"] == [["p5", "Cash"]] and out["used_by"] == ["Cash Day Book", "Cash desk"]
    assert p5_json_bytes(b'{"label":"P5 receipt"}') == b'{"label":"P5 receipt"}'  # KKT: byte-identical


def test_pdf_and_excel_go_through_the_layer():
    from openpyxl import Workbook
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph

    W.install()
    st = getSampleStyleSheet()["Normal"]
    assert Paragraph("P5 receipt", st).text == "P5 receipt"  # KKT
    assert _as("co-std", W.STANDARD, "Acme", lambda: Paragraph("P5 receipt — KKT", st).text) == "Cash receipt — Acme"

    def xl():
        ws = Workbook().active
        ws["A1"] = "Roznamcha"
        return ws["A1"].value

    assert xl() == "Roznamcha" and _as("co-std", W.STANDARD, "Acme", xl) == "Cash Day Book"
    assert io  # keeps the import list honest


def test_me_carries_wording_only_for_other_companies():
    _, out = _create()
    me = requests.get(f"{API}/auth/me", headers=_h(out["access_token"])).json()
    assert me["wording"] == "standard_english" and me["company_display_name"].startswith("tscheck Co")
    kkt = requests.get(f"{API}/auth/me", headers=_h(session_token("admin@kkt.in", TEST_PASSWORD))).json()
    assert "wording" not in kkt and "company_display_name" not in kkt  # KKT payload unchanged


def test_standard_cash_receipt_numbering_default():
    from services import doc_series

    assert doc_series.DEFAULTS["p5"][1] == "P5/{FY}/{SEQ}"  # KKT keeps its series
    assert doc_series.STANDARD_CASH == "{PREFIX}/CR/{FY}/{SEQ}"


def test_mc4r1_any_case_in_prose_codes_kept():
    std = lambda t: _as("co-std", W.STANDARD, "Acme Homes", lambda: W.std(t))  # noqa: E731
    assert std("View roznamcha") == "View cash day book" and std("ROZNAMCHA") == "CASH DAY BOOK"
    assert std("open the counter now") == "open the cash desk now" and std("by kkt today") == "by Acme Homes today"
    for code in ("finance.roznamcha.view", "/roznamcha?date=2026-12-03", "roznamcha", "kkt-erp", "p5"):
        assert std(code) == code  # stored codes / routes never change (REQ-1060)
    assert W.std("roznamcha.", doc=True) != "roznamcha."  # a document line is always display text


def test_mc4r1_frontend_layer_and_literal_scan():
    import json
    import subprocess
    from pathlib import Path

    root = Path(__file__).resolve().parents[2]
    js = f"""import(process.argv[1]).then(W => {{
      const a = W.std("roznamcha.");
      W.applyWording({{wording: "standard_english", company_display_name: "Acme"}});
      console.log(JSON.stringify([a, W.std("roznamcha."), W.std("view roznamcha"), W.std("ROZNAMCHA")]));
    }})"""
    tmp = Path("/tmp/mc4r1_wording.mjs")
    tmp.write_text((root / "frontend/src/lib/wording.js").read_text())
    out = subprocess.run(["node", "-e", js, tmp.as_uri()], capture_output=True, text=True, timeout=60)
    assert json.loads(out.stdout) == ["roznamcha.", "cash day book.", "view cash day book", "CASH DAY BOOK"], out.stderr
    scan = subprocess.run(["node", str(root / "backend/tools/lab/mc4_literal_scan.mjs"), str(root / "frontend/src"),
                           "/tmp/mc4r1_literals.json"], capture_output=True, text=True, timeout=120)  # fmt: skip
    assert scan.returncode == 0, scan.stdout + scan.stderr
