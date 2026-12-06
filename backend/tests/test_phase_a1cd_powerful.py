"""Phase A1-c/d: FIN-4 GST Register, FIN-5 Forecast, FIN-1 Refunds drill, exports and instant repeats."""

import io
import time

import pypdf
import requests
from openpyxl import load_workbook

from services import clock
from tests.conftest import BASE
from tests.test_phase_a1a_powerful import _db, _fin1

API = f"{BASE}/api"


def _run(h, code, f=None):
    r = requests.post(f"{API}/powerful/fin/{code}", json={"filters": f or {}}, headers=h, timeout=120)
    assert r.status_code == 200, r.text
    return r.json()


def _drill(h, code, by, id_, f=None):
    body = {"by": by, "id": id_, "filters": f or {}}
    return requests.post(f"{API}/powerful/fin/{code}/drill", json=body, headers=h, timeout=120).json()


def test_fin4_is_account_only_for_everyone_and_ties(admin_headers):
    fy = {"from_date": "2025-04-01", "to_date": clock.today().isoformat()}
    r = _run(admin_headers, "FIN-4", fy)
    assert r["account_only"] is True and r["ties_ok"], [x for x in r["ties"] if not x["ok"]]
    t = r["totals"]
    assert t["gst"] == t["cgst"] + t["sgst"] + t["igst"] == sum(x["gst"] for x in r["invoices"])
    assert t["total"] == t["taxable"] + t["gst"]
    assert all(x["number"].startswith("KKT/INV/") for x in r["invoices"])
    # every invoice is the tax invoice of a real Account receipt (never a P5-mode receipt)
    db = _db()
    mine = {d["payment_id"] for d in db.doc_numbers.find({"series": "invoice"}, {"payment_id": 1})}
    pids = {
        p["id"]: p for p in db.payments.find({"id": {"$in": list(mine)}}, {"_id": 0, "id": 1, "payment_mode_code": 1})
    }
    assert all(p.get("payment_mode_code") != "CASH" for p in pids.values())
    d = _drill(admin_headers, "FIN-4", "all", None, fy)
    assert d["count"] == t["invoices"]
    if r["rates"]:
        x = r["rates"][0]
        assert _drill(admin_headers, "FIN-4", "rate", str(x["rate"]), fy)["count"] == x["n"]


def test_fin5_ties_to_fin1_and_invents_no_date(admin_headers):
    r, f1 = _run(admin_headers, "FIN-5"), _fin1(admin_headers)
    assert r["ties_ok"], [x for x in r["ties"] if not x["ok"]]
    assert r["totals"]["billed"] == f1["totals"]["due"] and r["totals"]["expected"] == f1["totals"]["notbilled"]
    assert sum(m["total"] for m in r["months"]) == r["totals"]["billed"] + r["totals"]["expected"]
    nos = [s for s in r["stages"] if not s["date"]]
    assert sum(s["expected"] for s in nos) == r["totals"]["unscheduled"]
    rows = _drill(admin_headers, "FIN-5", "bucket", "Not yet scheduled — no planned date")["rows"]
    assert all(x["date"] is None for x in rows)
    assert sum(x["amount"] for x in _drill(admin_headers, "FIN-5", "kind", "Billed")["rows"]) >= r["totals"]["billed"]


def test_refunds_owed_cube_drills_to_cancelled_bookings(admin_headers):
    r = _fin1(admin_headers)
    d = _drill(admin_headers, "FIN-1", "flow", "refund")
    assert d["count"] == r["totals"]["refunds_n"]
    assert sum(x["due"] for x in d["rows"]) == r["totals"]["refunds_owed"]
    db = _db()
    for x in d["rows"]:
        assert db.bookings.find_one({"id": x["booking_id"]}, {"status": 1})["status"] == "Cancelled"
    assert all(x.get("k_flow") != "refund" for x in _drill(admin_headers, "FIN-1", "all", None)["rows"])


def test_home_loan_drill_lists_october_rows(admin_headers):
    f = {"from_date": "2026-10-01", "to_date": "2026-10-31"}
    r = _run(admin_headers, "FIN-2", f)
    d = _drill(admin_headers, "FIN-2", "mode", "LOAN_DISBURSEMENT", f)
    assert r["totals"]["loan"] > 0 and d["count"] > 0
    assert sum(x["amount"] for x in d["rows"]) == r["totals"]["loan"]


def test_exports_match_screen_and_repeat_instantly(admin_headers):
    for code in ("FIN-1", "FIN-2", "FIN-3", "FIN-4", "FIN-5"):
        r = _run(admin_headers, code)
        for fmt in ("pdf", "xlsx"):
            url = f"{API}/powerful/fin/{code}/export/{fmt}"
            a = requests.post(url, json={"filters": {}}, headers=admin_headers, timeout=120)
            assert a.status_code == 200, a.text[:200]
            t = time.perf_counter()
            b = requests.post(url, json={"filters": {}}, headers=admin_headers, timeout=120)
            assert b.status_code == 200 and (time.perf_counter() - t) < 2.5
            if fmt == "pdf":
                text = "".join(p.extract_text() for p in pypdf.PdfReader(io.BytesIO(a.content)).pages)
                assert code in text and ("Ties to ledger" in text) == r["ties_ok"]
            else:
                wb = load_workbook(io.BytesIO(a.content))
                assert wb.sheetnames[0] == "Summary" and wb.worksheets[0]["A1"].value.startswith(code)
    bad = requests.post(
        f"{API}/powerful/fin/FIN-1/export/docx", json={"filters": {}}, headers=admin_headers, timeout=30
    )
    assert bad.status_code == 404


def test_repeat_json_is_cached(admin_headers):
    f = {"as_of": "2026-09-30"}
    _run(admin_headers, "FIN-3", f)
    t = time.perf_counter()
    _run(admin_headers, "FIN-3", f)
    assert time.perf_counter() - t < 2.0
