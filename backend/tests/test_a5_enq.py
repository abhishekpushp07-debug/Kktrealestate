"""Phase A5: ENQ-1…5 Powerful Inquiries — ties (REQ-877), permissions (REQ-878), on-time rule (REQ-874), pipeline label
(REQ-876), headlines (REQ-880), freshness (REQ-881), phones as in the classic register, exports with the Data sheet."""

import io
import re
import uuid

import requests
from openpyxl import load_workbook

from tests.conftest import BASE, TEST_PASSWORD, session_token

API = f"{BASE}/api"
CODES = ("ENQ-1", "ENQ-2", "ENQ-3", "ENQ-4", "ENQ-5")


def _h(email):
    return {"Authorization": f"Bearer {session_token(email, TEST_PASSWORD)}"}


def _run(h, code, f=None, path=""):
    return requests.post(f"{API}/powerful/enq/{code}{path}", json={"filters": f or {}}, headers=h, timeout=120)


def test_every_enq_opens_and_ties(admin_headers):
    for code in CODES:
        r = _run(admin_headers, code)
        assert r.status_code == 200, (code, r.text[:200])
        d = r.json()
        assert d["ties_ok"] is True, (code, [t for t in d["ties"] if not t["ok"]])
        assert d["definitions"] and "items" not in d


def test_permissions_req_878():
    nv, sales = _h("tscheck.novisit@kkt.in"), _h("sales@kkt.in")
    for code in CODES:
        assert _run(nv, code).status_code == (403 if code == "ENQ-4" else 200), code
        assert _run(sales, code).status_code in (403, 404), code
    assert _run(nv, "ENQ-4", path="/export/xlsx").status_code == 403
    assert requests.post(f"{API}/powerful/enq/ENQ-4/drill", json={"filters": {}, "by": "cube", "id": "visits"},
                         headers=nv, timeout=60).status_code == 403  # fmt: skip
    meta = requests.get(f"{API}/powerful/meta", headers=nv, timeout=60).json()
    enq = next(s for s in meta["sections"] if s["key"] == "enq")
    assert [r["code"] for r in enq["reports"]] == ["ENQ-1", "ENQ-2", "ENQ-3", "ENQ-5"]


def test_on_time_rule_req_874_and_pipeline_label(admin_headers):
    d = _run(admin_headers, "ENQ-3").json()
    by = {x["name"]: x["result"] for x in d["discipline"]}
    assert by.get("tscheck-a5 Late") == "Late" and by.get("tscheck-a5 On time") == "On time", by
    assert d["totals"]["missed"] == d["totals"]["overdue"]
    e5 = _run(admin_headers, "ENQ-5").json()
    assert any(x["term"] == "Pipeline value (stated budgets)" for x in e5["definitions"])
    assert any(r["status"] == "Lost" and r["lost_reason"] == "Budget mismatch" for r in e5["lost_rows"])
    e4 = _run(admin_headers, "ENQ-4").json()
    st = {v["name"]: v["status"] for v in e4["visits"]}
    assert st.get("tscheck-a5 Visited") == "Completed" and st.get("tscheck-a5 No-show") == "No-show", st


def test_cube_drill_rows_equal_figure(admin_headers):
    d = _run(admin_headers, "ENQ-3").json()
    r = requests.post(f"{API}/powerful/enq/ENQ-3/drill", json={"filters": {}, "by": "cube", "id": "overdue"},
                      headers=admin_headers, timeout=60).json()  # fmt: skip
    assert r["count"] == d["totals"]["overdue"]
    e1 = _run(admin_headers, "ENQ-1").json()
    r = requests.post(f"{API}/powerful/enq/ENQ-1/drill", json={"filters": {}, "by": "cube", "id": "Converted"},
                      headers=admin_headers, timeout=60).json()  # fmt: skip
    assert r["count"] == e1["totals"]["booked"]


def test_phones_as_classic_register(admin_headers):
    reg = requests.get(f"{API}/reports/v3/lead-register", params={"page_size": 500, "cols": "lead_number,phone",
                       "period_from": "2000-01-01"}, headers=admin_headers, timeout=60).json()  # fmt: skip
    classic = {r["lead_number"]: r.get("phone") for r in reg["rows"]}
    ours = {r["lead_number"]: r.get("phone") for r in _run(admin_headers, "ENQ-5").json()["register"]}
    assert ours and all(classic.get(k) == v for k, v in ours.items() if k in classic)


def test_headlines_and_freshness_req_881(admin_headers):
    cards = requests.get(f"{API}/powerful/headlines", headers=admin_headers, timeout=60).json()["cards"]
    assert cards["ENQ-1"]["label"] == "Inquiries this month" and cards["ENQ-3"]["label"] == "Overdue follow-ups"
    before = _run(admin_headers, "ENQ-1").json()["totals"]
    body = {
        "name": f"tscheck-a5 fresh {uuid.uuid4().hex[:4]}",
        "phone": f"97{uuid.uuid4().int % 10**8:08d}",
        "source": "Website",
    }
    lid = requests.post(f"{API}/leads", json=body, headers=admin_headers, timeout=60).json()["id"]
    requests.post(f"{API}/leads/{lid}/stage", json={"status": "Contacted"}, headers=admin_headers, timeout=60)
    after = _run(admin_headers, "ENQ-1").json()["totals"]
    assert after["inquiries"] == before["inquiries"] + 1 and after["this_month"] == before["this_month"] + 1
    e3 = _run(admin_headers, "ENQ-3").json()
    assert e3["totals"]["responded"] >= 1


def test_exports_have_data_sheet(admin_headers):
    for code in CODES:
        x = _run(admin_headers, code, path="/export/xlsx")
        assert x.status_code == 200, code
        assert "Data" in load_workbook(io.BytesIO(x.content)).sheetnames
        p = _run(admin_headers, code, path="/export/pdf")
        assert p.status_code == 200 and p.content[:4] == b"%PDF", code
        assert re.search(rb"/Count \d+", p.content)
