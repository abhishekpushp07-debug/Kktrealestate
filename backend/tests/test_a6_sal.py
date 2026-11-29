"""Phase A6: SAL-1…5 Powerful Sales & Bookings: ties (Q-160), permissions (REQ-892), no-P5 (REQ-891), "Recorded by",
price-change timeline, health rule, headlines, freshness (REQ-895), exports with the Data sheet."""

import io
import json
import re

import requests
from openpyxl import load_workbook

from tests.conftest import BASE, TEST_PASSWORD, session_token

API = f"{BASE}/api"
CODES = ("SAL-1", "SAL-2", "SAL-3", "SAL-4", "SAL-5")
LEAK = re.compile(r"\bP5\b|\bcash\b|\bdeal\b|list_value|avg_rate|avg_discount|\"discount\"", re.I)


def _h(email):
    return {"Authorization": f"Bearer {session_token(email, TEST_PASSWORD)}"}


def _run(h, code, f=None, path=""):
    return requests.post(f"{API}/powerful/sal/{code}{path}", json={"filters": f or {}}, headers=h, timeout=120)


def test_every_sal_opens_and_ties(admin_headers):
    for code in CODES:
        r = _run(admin_headers, code)
        assert r.status_code == 200, (code, r.text[:200])
        assert r.json()["ties_ok"] is True, (code, [t for t in r.json()["ties"] if not t["ok"]])


def test_sal1_equals_classic_booking_register(admin_headers):
    t = _run(admin_headers, "SAL-1").json()["totals"]
    br = requests.get(f"{API}/reports/v3/booking-register", params={"booking_status": "Active,Completed", "period_from": "2000-01-01",
                      "page_size": 1}, headers=admin_headers, timeout=60).json()  # fmt: skip
    assert (t["bookings"], t["booked"], t["discount"]) == (
        br["count"],
        br["totals"]["agreement_value"],
        br["totals"]["discount"],
    )


def test_sal3_recorded_by_and_price_timeline(admin_headers):
    d = _run(admin_headers, "SAL-3").json()
    assert "approved by" not in json.dumps(d).lower()
    assert all("recorded_by" in r for r in d["discounts"])
    cards = [c for c in d["price_changes"] if c["project"] == "tscheck-a6 Project"]
    assert [c["name"] for c in cards] == ["tscheck-a6 v1", "tscheck-a6 v2"]
    assert cards[0]["first"] and cards[1]["status"] == "Active" and cards[1]["applied_on"]
    assert [x["change"] for x in cards[1]["rates"]] == [250, 250] and cards[1]["rates"][0]["change_pct"] == 5.0


def test_no_p5_req_891():
    ao = _h("accounts.ao@kkt.in")
    for code in CODES:
        r = _run(ao, code)
        assert r.status_code == 200, code
        d = r.json()
        for k in ("register", "pending", "rows", "people"):  # names are user data, not labels
            for x in d.get(k) or []:
                for f in ("customer_name", "broker", "sales_person", "flat"):
                    x.pop(f, None)
        assert d["account_only"] is True and not LEAK.search(json.dumps(d)), (code, LEAK.findall(json.dumps(d))[:5])
    s3 = _run(ao, "SAL-3").json()
    assert "discounts" not in s3 and s3["price_changes"]
    names = {
        v
        for r in _run(ao, "SAL-1").json()["register"]
        for k in ("customer_name", "broker", "sales_person", "flat")
        if (v := r.get(k))
    }  # fmt: skip  (user-entered names are data, not P5 labels)
    x = _run(ao, "SAL-1", path="/export/xlsx")
    wb = load_workbook(io.BytesIO(x.content))
    text = " ".join(
        str(c.value) for ws in wb for row in ws.iter_rows() for c in row if c.value is not None and c.value not in names
    )
    assert not re.search(r"\bP5\b|List value|Discount", text)


def test_permissions_req_892():
    sales = _h("sales@kkt.in")
    for code in CODES:
        assert _run(sales, code).status_code in (200, 403), code
    nv = _h("tscheck.novisit@kkt.in")  # Accounts permissions: no discount register
    meta = requests.get(f"{API}/powerful/meta", headers=nv, timeout=60).json()
    sec = next((s for s in meta["sections"] if s["key"] == "sal"), {"reports": []})
    has3 = "SAL-3" in [r["code"] for r in sec["reports"]]
    perms = requests.get(f"{API}/auth/me", headers=nv, timeout=60).json().get("permissions", [])
    assert has3 == ("reports.discount_register.view" in perms)
    if not has3:
        assert _run(nv, "SAL-3").status_code == 403
        assert _run(nv, "SAL-3", path="/export/pdf").status_code == 403


def test_headlines(admin_headers):
    cards = requests.get(f"{API}/powerful/headlines", headers=admin_headers, timeout=60).json()["cards"]
    assert cards["SAL-1"]["label"] == "Bookings this month" and cards["SAL-5"]["label"] == "At risk"
    assert cards["SAL-1"]["value"] == _run(admin_headers, "SAL-1").json()["totals"]["this_month"]


def test_exports_have_data_sheet(admin_headers):
    for code in CODES:
        x = _run(admin_headers, code, path="/export/xlsx")
        assert x.status_code == 200 and "Data" in load_workbook(io.BytesIO(x.content)).sheetnames, code
        p = _run(admin_headers, code, path="/export/pdf")
        assert p.status_code == 200 and p.content[:4] == b"%PDF", code
