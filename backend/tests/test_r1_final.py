"""R1 final tester round (iteration_29): hub figures = report KPIs, company-summary Total = Σ tower rows, receipts before the
invoice series are labelled, every non-cover PDF page carries the ties stamp."""

import io
import os

import pytest
import requests
from pymongo import MongoClient

from tests.conftest import TEST_DB
from tests.test_phase_r1 import API, _book

NUM = ("flats", "sold_regular", "sold_family", "remaining", "area_sqft", "total_deal_value", "bills_raised",
       "cash_received", "account_self", "home_loan", "total_due", "advance_total")  # fmt: skip


def _post(h, path, body):
    r = requests.post(f"{API}{path}", json=body, headers=h, timeout=120)
    assert r.status_code == 200, r.text
    return r.json()


@pytest.mark.load_sensitive  # compares several reads; a parallel writer between them is not a defect
def test_hub_tile_figures_equal_the_report_kpis(admin_headers):
    h = admin_headers
    hub = requests.get(f"{API}/universal/hub-figures", headers=h, timeout=120).json()
    for preset, key in (("finance", "received"), ("project", "total_deal_value"), ("company", "total_due")):
        run = _post(h, "/universal/run", {"preset": preset})
        kpi = {k["key"]: k for k in run["sections"]["exec"]["kpis"]}[key]
        assert hub[preset]["amount_paise"] == kpi["value"] and hub[preset]["label"] == kpi["label"], preset
    inv = _post(h, "/universal/run", {"preset": "inventory"})["sections"]["inventory"]
    assert hub["inventory"]["amount_paise"] == inv["unsold_value"]
    cust = _post(h, "/universal/run", {"preset": "customer"})["sections"]["customers"]["lines"]["All"]
    assert hub["customer"]["amount_paise"] == cust["total_due"]
    assert hub["company-summary"]["amount_paise"] == _post(h, "/universal/reports/company-summary", {})["money_total"]
    assert hub["dues-list"]["amount_paise"] == _post(h, "/universal/reports/dues-list", {})["total"]
    assert hub["method-analysis"]["amount_paise"] == _post(h, "/universal/reports/method-analysis", {})["total"]
    tc = {k["key"]: k["value"] for k in _post(h, "/universal/reports/tower-complete", {})["kpis"]}
    assert hub["tower-complete"]["amount_paise"] == tc["total_due"]


def test_company_summary_total_row_is_the_sum_of_tower_rows(admin_headers):
    t = _post(admin_headers, "/universal/reports/company-summary", {})["towers"]
    for k in NUM:
        assert t["total"][k] == sum(r[k] or 0 for r in t["rows"]), k
    w = [(r["progress_pct"], r["flats"]) for r in t["rows"] if r.get("progress_pct") is not None]
    if w:
        assert t["total"]["progress_pct"] == round(sum(p * n for p, n in w) / sum(n for _, n in w), 1)


def test_receipts_before_the_invoice_series_are_labelled_not_null(admin_headers):
    ma = _post(admin_headers, "/universal/reports/method-analysis", {})
    rec = ma["receipts"]
    assert rec and all(
        r["document"] is None or r["document"] == "— (before invoice series)" or "/" in r["document"] for r in rec
    )
    # a null is a receipt posted after the series began without a number — only seeded story rows may do that here
    nulls = [r["receipt_number"] for r in rec if r["document"] is None]
    db = MongoClient(os.environ["MONGO_URL"])[TEST_DB]
    odd = [p["receipt_number"] for p in db.payments.find({"receipt_number": {"$in": nulls}}, {"remarks": 1, "receipt_number": 1})
           if not str(p.get("remarks") or "").startswith("story:")]  # fmt: skip
    assert not odd, odd


def test_every_non_cover_page_carries_the_ties_stamp(admin_headers):
    from pypdf import PdfReader

    j = _book(admin_headers, sections=["exec", "money", "inventory", "checks"], format="pdf")
    assert j["status"] == "done", j
    pdf = requests.get(f"{API}/universal/books/{j['id']}/file", headers=admin_headers, timeout=60).content
    pages = PdfReader(io.BytesIO(pdf)).pages
    missing = [i for i, p in enumerate(pages, 1) if i > 1 and "Ties to ledger" not in (p.extract_text() or "")]
    assert not missing, missing
