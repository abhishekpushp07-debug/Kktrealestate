"""Phase A2 P1/P2: multi-section Powerful shell (FIN untouched) and CUS-1 Customer 360 Statement Book."""

import io
import json
import time

import pypdf
import requests

from tests.conftest import BASE
from tests.test_phase_a1a_powerful import account_only_login
from tests.test_phase_a1b_r1_leak import LEAK, _data_names, _walk

API = f"{BASE}/api"


def _cus1(h, f=None):
    r = requests.post(f"{API}/powerful/cus/CUS-1", json={"filters": f or {}}, headers=h, timeout=120)
    assert r.status_code == 200, r.text
    return r.json()


def test_sections_in_meta_and_aliases(admin_headers):
    m = requests.get(f"{API}/powerful/meta", headers=admin_headers, timeout=60).json()
    assert [s["key"] for s in m["sections"]] == [
        "fin",
        "cus",
        "inv",
        "prj",
        "enq",
        "sal",
    ]  # A3-4 Inventories, A4 Projects, A5 Inquiries, A6 Sales
    assert [r["code"] for r in m["reports"]] == ["FIN-1", "FIN-2", "FIN-3", "FIN-4", "FIN-5"]  # FIN list unchanged
    a = requests.post(f"{API}/powerful/fin/FIN-1", json={"filters": {}}, headers=admin_headers, timeout=60)
    assert a.status_code == 200 and a.json()["code"] == "FIN-1"
    assert requests.post(f"{API}/powerful/cus/FIN-1", json={"filters": {}}, headers=admin_headers).status_code == 404
    assert requests.post(f"{API}/powerful/fin/CUS-1", json={"filters": {}}, headers=admin_headers).status_code == 404


def test_cus1_ties_and_regular_before_family(admin_headers):
    r = _cus1(admin_headers)
    assert r["ties_ok"], [t for t in r["ties"] if not t["ok"]]
    types = [c["customer_type"] for c in r["customers"]]
    assert types == sorted(types, key=lambda t: t != "Regular")  # Regular first, then Family
    t = r["totals"]
    assert t["due"] == sum(c["due"] for c in r["customers"]) and t["net"] == t["due"] - t["advance"]
    for c in r["customers"]:
        assert c["due"] == sum(b["due"] for b in c["bookings"])


def test_cus1_timeline_drill_is_the_statement(admin_headers):
    """REQ-1350: the drill and the statement over the SAME bookings — CUS-1's (live by default, REQ-759); the
    statement also lists the customer's cancelled bookings, so only its rows of those bookings are summed."""
    r = _cus1(admin_headers)
    c = next(x for x in r["customers"] if x["billed"])
    live = {b["booking_id"] for b in c["bookings"]}
    d = requests.post(f"{API}/powerful/cus/CUS-1/drill", json={"filters": {}, "by": "customer", "id": c["customer_id"]},
                      headers=admin_headers, timeout=60).json()  # fmt: skip
    rows: list = []  # the statement is paged: read every page
    for page in range(1, 1000):
        st = requests.get(f"{API}/reports/v3/customer-statement", params={"customer": c["customer_id"], "page": page},
                          headers=admin_headers, timeout=60).json()  # fmt: skip
        rows += st["rows"]
        if not st["rows"] or len(rows) >= st["count"]:
            break
    assert {x["booking_id"] for x in d["rows"]} <= live
    same = sum(x["bill"] for x in rows if x["booking_id"] in live)
    assert sum(x["bill"] for x in d["rows"]) == same == c["billed"]


def test_cus1_account_only_no_p5_anywhere():
    names = _data_names()
    with account_only_login() as h:
        r = _cus1(h)
        assert r["account_only"] is True
        bad: list = []
        _walk(r, "CUS-1", names, bad)
        c = r["customers"][0]
        d = requests.post(f"{API}/powerful/cus/CUS-1/drill", json={"filters": {}, "by": "customer", "id": c["customer_id"]},
                          headers=h, timeout=60).json()  # fmt: skip
        _walk(d, "CUS-1 drill", names, bad)
        assert not bad, bad[:10]
        pdf = requests.post(f"{API}/powerful/cus/CUS-1/export/pdf", json={"filters": {}}, headers=h, timeout=300)
        pages = [p.extract_text() or "" for p in pypdf.PdfReader(io.BytesIO(pdf.content)).pages]
        hits = [w for t in pages for w in LEAK.findall(t)]
        assert not [w for w in hits if not any(w.lower() in n.lower() for n in names)], set(hits)


def test_cus1_book_pages_filters_and_background_job(admin_headers):
    f = {"customer_type": ["Regular"]}
    r = requests.post(f"{API}/powerful/cus/CUS-1/export/pdf", json={"filters": f}, headers=admin_headers, timeout=300)
    assert r.status_code == 200 and r.content[:4] == b"%PDF"
    pages = [p.extract_text() or "" for p in pypdf.PdfReader(io.BytesIO(r.content)).pages]
    n = len(pages)
    assert all(f"Page {i + 1} of {n}" in t and "Filters: Customer type = Regular" in t for i, t in enumerate(pages))
    assert n > len(_cus1(admin_headers, f)["customers"])  # cover/contents + one page (or more) per customer
    j = requests.post(f"{API}/powerful/cus/CUS-1/export/pdf?background=true", json={"filters": f},
                      headers=admin_headers, timeout=60)  # fmt: skip
    assert j.status_code == 202 and j.json()["message"].startswith("Preparing ")
    jid = json.loads(j.content)["id"]
    for _ in range(120):
        s = requests.get(f"{API}/powerful/books/{jid}", headers=admin_headers, timeout=30).json()
        if s["status"] != "running":
            break
        time.sleep(1)
    assert s["status"] == "done" and s["progress"] == 100, s
    b = requests.get(f"{API}/powerful/books/{jid}/file", headers=admin_headers, timeout=60)
    assert b.status_code == 200 and len(pypdf.PdfReader(io.BytesIO(b.content)).pages) == n


def test_powerful_entry_needs_login():
    assert requests.get(f"{API}/powerful/meta", timeout=30).status_code in (401, 403)


def _codes_everywhere(h) -> tuple[set, set, set]:
    from openpyxl import load_workbook

    scr = {c["code"] for c in _cus1(h)["customers"]}
    pdf = requests.post(f"{API}/powerful/cus/CUS-1/export/pdf", json={"filters": {}}, headers=h, timeout=300)
    text = "".join(p.extract_text() or "" for p in pypdf.PdfReader(io.BytesIO(pdf.content)).pages)
    xl = requests.post(f"{API}/powerful/cus/CUS-1/export/xlsx", json={"filters": {}}, headers=h, timeout=300)
    ws = load_workbook(io.BytesIO(xl.content))["Customers"]
    return scr, {c for c in scr if c in text}, {r[1] for r in ws.iter_rows(min_row=2, values_only=True) if r[1]}


def test_cus1_every_customer_for_both_visibilities(admin_headers):
    """Root A2: an Account-only viewer sees EVERY customer (Account figures) — screen, Statement Book and Excel."""
    a = _codes_everywhere(admin_headers)
    with account_only_login() as h:
        o = _codes_everywhere(h)
    assert a[0] and a[0] == a[1] == a[2] == o[0] == o[1] == o[2], [len(x) for x in a + o]
