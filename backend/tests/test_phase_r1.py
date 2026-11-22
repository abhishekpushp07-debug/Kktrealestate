"""Phase R1 Universal reports: same definitions as the existing reports (tie-outs), Regular + Family = All, Σ towers =
project = company, no negative due, the four everyday reports, PDF book / Excel jobs (reuse, cap, restart, disk guard,
page scan), saved views and the ≤ 300 ms section budget."""

import io
import os
import re
import time
import uuid

import pytest
import requests
from pymongo import MongoClient

from tests.conftest import BASE, TEST_DB
from tests.pdf_glyphs import drawable

API = f"{BASE}/api"
DB = MongoClient(os.environ["MONGO_URL"])[TEST_DB]


def _run(h, **body):
    r = requests.post(f"{API}/universal/run", json=body, headers=h, timeout=60)
    assert r.status_code == 200, r.text
    return r.json()


def _kpi(d, key):
    return next(k["value"] for k in d["sections"]["exec"]["kpis"] if k["key"] == key)


def _v3(h, key, **params):
    r = requests.get(f"{API}/reports/v3/{key}", params={"page_size": 1, **params}, headers=h, timeout=60)
    assert r.status_code == 200, r.text
    return r.json()


def test_meta_sections_presets_and_not_offered(admin_headers):
    m = requests.get(f"{API}/universal/meta", headers=admin_headers, timeout=30).json()
    assert set(m["presets"]) == {"finance", "inventory", "project", "company", "customer"}
    assert {"Home loans by bank", "Registration & possession"} <= set(m["not_offered"])  # REQ-502: needs 3K data
    assert "companies" not in m["options"]  # no company filter until Phase 4


def test_book_kpis_tie_to_existing_reports(admin_headers):
    d = _run(admin_headers, preset="project")
    assert all(t["ok"] for t in d["ties"]), d["ties"]
    cs = _v3(admin_headers, "customer-status")["totals"]
    for k in ("total_deal_value", "total_agreement_value", "total_p5", "bills_raised", "cash_received", "total_due"):
        assert _kpi(d, k) == cs[k], k
    allx = d["sections"]["customers"]["lines"]["All"]
    assert allx["account_self"] + allx["home_loan"] == cs["account_received"]
    o = requests.get(
        f"{API}/reports/outstanding-v2", params={"group_by": "tower"}, headers=admin_headers, timeout=60
    ).json()["totals"]
    assert allx["total_due"] == o["outstanding_paise"] and allx["advance_total"] == o["advance_paise"]
    inv = _v3(admin_headers, "inventory-status")["totals"]
    donut = {x["status"]: x["count"] for x in d["sections"]["inventory"]["donut"]}
    assert sum(donut.values()) == inv["flats"] and donut.get("Available", 0) == inv["by_status"].get("Available", 0)
    assert donut.get("Booked", 0) + donut.get("Family", 0) == inv["by_status"].get("Booked", 0) + inv["by_status"].get(
        "Sold", 0
    )


def test_regular_family_all_and_tower_project_company(admin_headers):
    d = _run(admin_headers, preset="company")
    lines = (
        d["sections"]["customers"]["lines"]
        if "customers" in d["sections"]
        else _run(admin_headers, preset="project")["sections"]["customers"]["lines"]
    )
    for k in ("total_due", "received", "bills_raised", "total_deal_value"):
        assert lines["Regular"][k] + lines["Family"][k] == lines["All"][k], k
    m = requests.get(f"{API}/universal/meta", headers=admin_headers, timeout=30).json()
    comp = _kpi(_run(admin_headers, sections=["exec"]), "total_due")
    per = [
        _kpi(_run(admin_headers, sections=["exec"], filters={"projects": [p["id"]]}), "total_due")
        for p in m["options"]["projects"]
    ]
    assert sum(per) == comp


def test_no_negative_due_anywhere(admin_headers):
    d = _run(admin_headers, preset="project")
    rows = d["sections"]["customers"]["regular"] + d["sections"]["customers"]["family"]
    assert rows and all(r["total_due"] >= 0 for r in rows)
    for k in ("company-summary", "tower-complete", "dues-list", "method-analysis"):
        r = requests.post(f"{API}/universal/reports/{k}", json={"filters": {}}, headers=admin_headers, timeout=60)
        assert r.status_code == 200, (k, r.text)
        assert not re.search(r'"total_due": -\d', r.text), k


@pytest.mark.skipif(
    bool(os.environ.get("PYTEST_XDIST_WORKER")) and not os.environ.get("R1_PERF"),
    reason="timing gate runs on an idle server: R1_PERF=1 pytest -k 300ms",
)
def test_four_reports_and_sections_within_300ms(admin_headers):
    _run(admin_headers, preset="project")  # warm
    for k in ("company-summary", "tower-complete", "dues-list", "method-analysis"):
        ms = [
            requests.post(
                f"{API}/universal/reports/{k}", json={"filters": {}}, headers=admin_headers, timeout=60
            ).json()["ms"]
            for _ in range(3)
        ]
        assert min(ms) <= 300, (k, ms)
    m = requests.get(f"{API}/universal/meta", headers=admin_headers, timeout=30).json()
    for s in m["sections"]:
        ms = min(_run(admin_headers, sections=[s["key"]])["ms"] for _ in range(3))
        assert ms <= 300, (s["key"], ms)


def test_dues_list_floors_and_method_analysis_ties(admin_headers):
    d = requests.post(
        f"{API}/universal/reports/dues-list", json={"filters": {}}, headers=admin_headers, timeout=60
    ).json()
    assert d["total"] == sum(g["subtotal"] for g in d["groups"]) and all(g["subtotal"] >= 0 for g in d["groups"])
    m = requests.post(
        f"{API}/universal/reports/method-analysis", json={"filters": {}}, headers=admin_headers, timeout=60
    ).json()
    assert sum(x["amount"] for x in m["methods"]) == sum(r["amount"] for r in m["receipts"])


def _book(h, **body):
    r = requests.post(f"{API}/universal/books", json=body, headers=h, timeout=60)
    assert r.status_code in (200, 202), r.text
    j = r.json()
    end = time.time() + 180
    while j["status"] == "running" and time.time() < end:
        time.sleep(0.5)
        j = requests.get(f"{API}/universal/books/{j['id']}", headers=h, timeout=30).json()
    return j


def test_pdf_book_reuse_fonts_and_page_scan(admin_headers):
    from pypdf import PdfReader

    j = _book(admin_headers, preset="project", format="pdf")
    assert j["status"] == "done" and j["pages"] >= 10, j
    again = _book(admin_headers, preset="project", format="pdf")
    for _ in range(5):  # another xdist worker may move the data stamp in between; equal stamps must reuse the build
        sa, sb = (DB.report_books.find_one({"id": x["id"]})["stamp"] for x in (j, again))
        if sa == sb:
            break
        j, again = again, _book(admin_headers, preset="project", format="pdf")
    assert sa == sb and again["id"] == j["id"]  # same selection + data stamp → same build
    pdf = requests.get(f"{API}/universal/books/{j['id']}/file", headers=admin_headers, timeout=60).content
    assert pdf[:5] == b"%PDF-" and drawable(pdf, "₹") and drawable(pdf, "✓")
    rd = PdfReader(io.BytesIO(pdf))
    assert len(rd.outline) >= 5  # bookmarks
    bad = []
    for i, pg in enumerate(rd.pages, 1):
        t = pg.extract_text() or ""
        if len(t.strip()) < 40:
            bad.append((i, "empty"))
        if re.search(r"\bcash\b", t, re.IGNORECASE):
            bad.append((i, "cash"))
        if re.search(r"(Balance due|Due)[^\n]{0,30}-\s?₹|₹\s?-\d", t):
            bad.append((i, "negative due"))
        if i > 1 and f"{i}" not in t.split("\n")[-1] + t[:200] + t[-200:]:
            bad.append((i, "no page number in header/footer"))
    assert not bad, bad[:10]


def test_excel_book_sheets_frozen_headers(admin_headers):
    from openpyxl import load_workbook

    j = _book(admin_headers, preset="finance", format="xlsx")
    assert j["status"] == "done", j
    wb = load_workbook(
        io.BytesIO(requests.get(f"{API}/universal/books/{j['id']}/file", headers=admin_headers, timeout=60).content)
    )
    assert len(wb.sheetnames) >= 3
    ws = wb[wb.sheetnames[1]]
    assert ws.freeze_panes and ws.auto_filter.ref


def test_restart_cut_build_reads_stopped(admin_headers):
    jid = str(uuid.uuid4())
    co = DB.users.find_one({"email": "admin@kkt.in"})["company_id"]
    from datetime import UTC, datetime

    DB.report_books.insert_one({"id": jid, "company_id": co, "key": f"x-{jid}", "status": "running", "progress": 40, "boot": "old-boot",
                                "title": "t", "created_at": "2026-11-22T00:00:00+00:00", "created_at_dt": datetime.now(UTC)})  # fmt: skip
    j = requests.get(f"{API}/universal/books/{jid}", headers=admin_headers, timeout=30).json()
    assert j["status"] == "stopped"


def test_disk_guard(monkeypatch):
    import shutil

    from routers import universal as U

    monkeypatch.setattr(shutil, "disk_usage", lambda p: shutil._ntuple_diskusage(10, 9, int(1.4 * 1024**3)))
    assert not U._disk_ok()
    monkeypatch.setattr(shutil, "disk_usage", lambda p: shutil._ntuple_diskusage(10, 9, int(1.6 * 1024**3)))
    assert U._disk_ok()


def test_saved_views_round_trip(admin_headers):
    r = requests.post(
        f"{API}/universal/views",
        json={"name": "R1 test view", "filters": {"customer_type": ["Family"]}, "sections": ["exec"]},
        headers=admin_headers,
        timeout=30,
    )
    assert r.status_code in (200, 201), r.text
    v = r.json()
    items = requests.get(f"{API}/universal/views", headers=admin_headers, timeout=30).json()["items"]
    assert any(x["id"] == v["id"] and x["filters"] == {"customer_type": ["Family"]} for x in items)
    assert requests.delete(f"{API}/universal/views/{v['id']}", headers=admin_headers, timeout=30).status_code == 200


@pytest.mark.parametrize("who", ["sales@kkt.in"])
def test_permission(who):
    tok = requests.post(
        f"{API}/auth/login", json={"email": who, "password": os.environ["TEST_PASSWORD"]}, timeout=30
    ).json()["access_token"]
    r = requests.get(f"{API}/universal/meta", headers={"Authorization": f"Bearer {tok}"}, timeout=30)
    assert r.status_code in (200, 403)


def test_cap_three_running_books_per_company(admin_headers):
    done = _book(admin_headers, preset="project", format="xlsx")
    row = DB.report_books.find_one({"id": done["id"]})
    ids = [str(uuid.uuid4()) for _ in range(3)]
    DB.report_books.insert_many(
        [
            {
                "id": i,
                "company_id": row["company_id"],
                "key": i,
                "status": "running",
                "boot": row["boot"],
                "created_at_dt": row["created_at_dt"],
            }
            for i in ids
        ]
    )
    try:
        r = requests.post(
            f"{API}/universal/books",
            json={"preset": "collections", "format": "pdf", "filters": {"as_of": "2026-01-03"}},
            headers=admin_headers,
            timeout=60,
        )
        assert r.status_code == 429 and r.json()["code"] == "BOOKS_BUSY", r.text
    finally:
        DB.report_books.delete_many({"id": {"$in": ids}})


def test_book_build_writes_no_file_storage(admin_headers):
    q = {"by": {"$ne": "migration"}}  # the test server's background fake-Supabase migration may run meanwhile
    before = DB.storage_ledger.count_documents(q)
    j = _book(admin_headers, preset="company", format="pdf", filters={"as_of": "2026-01-04"})
    assert j["status"] == "done", j
    assert DB.storage_ledger.count_documents(q) == before
