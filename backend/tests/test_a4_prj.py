"""Phase A4: PRJ-1…5 Powerful Projects — permissions (REQ-862), no-P5 (REQ-863), engine-only unbilled (REQ-858),
baseline / re-planned (REQ-861), headlines (REQ-865), freshness (REQ-866), exports with the Data sheet (REQ-864)."""

import io
import re
import uuid
from datetime import date, timedelta

import requests
from openpyxl import load_workbook

from tests.conftest import BASE, TEST_PASSWORD, session_token

API = f"{BASE}/api"
CODES = ("PRJ-1", "PRJ-2", "PRJ-3", "PRJ-4", "PRJ-5")


def _h(email):
    return {"Authorization": f"Bearer {session_token(email, TEST_PASSWORD)}"}


def _run(h, code, f=None):
    return requests.post(f"{API}/powerful/prj/{code}", json={"filters": f or {}}, headers=h, timeout=120)


def test_every_prj_opens_and_ties(admin_headers):
    for code in CODES:
        r = _run(admin_headers, code)
        assert r.status_code == 200, (code, r.text[:200])
        d = r.json()
        assert d["code"] == code and d["ties_ok"] is True, (code, [t for t in d["ties"] if not t.get("ok", True)])
        assert d["definitions"] and "items" not in d


def test_permissions_req_862():
    ao, sales = _h("accounts.ao@kkt.in"), _h("sales@kkt.in")
    for code in CODES:
        want = 403 if code in ("PRJ-1", "PRJ-4") else 200
        assert _run(ao, code).status_code == want, code
        assert _run(sales, code).status_code in (403, 404), code
    assert _run(ao, "PRJ-1").json()["code"] == "FORBIDDEN"


def test_no_p5_account_only():
    ao = _h("accounts.ao@kkt.in")
    for code in ("PRJ-2", "PRJ-3", "PRJ-5"):
        d = _run(ao, code).json()
        text = str(d)
        assert d["account_only"] is True
        assert not re.search(r"p5|cash|total deal|avg_rate", text, re.I), (
            code,
            re.findall(r".{30}(?:p5|cash).{30}", text, re.I)[:3],
        )
    t3 = _run(ao, "PRJ-3").json()["totals"]
    assert "next_p5" not in t3 and t3["next_amount"] == t3["next_account"]


def test_unbilled_is_engine_state_and_named(admin_headers):
    d = _run(admin_headers, "PRJ-2").json()
    assert d["totals"]["unbilled_n"] == len(d["unbilled"])
    for u in d["unbilled"]:
        assert u["booking"] and u["stage"] and isinstance(u["amount"], int)
    assert [t for t in d["ties"] if "engine" in t["check"]][0]["ok"]


def test_actions_each_drill_to_rows(admin_headers):
    d = _run(admin_headers, "PRJ-1").json()
    assert len(d["facts"]) == 5
    for f in d["facts"]:
        r = requests.post(f"{API}/powerful/prj/PRJ-1/drill", json={"filters": {}, "by": "cube", "id": f["id"]},
                          headers=admin_headers, timeout=60)  # fmt: skip
        assert r.status_code == 200, r.text[:200]
        assert len(r.json()["rows"]) == f["n"], (f, len(r.json()["rows"]))


def test_baseline_replanned_and_fresh(admin_headers):
    """REQ-861 + REQ-866 on a throwaway tscheck tower: re-plan a pending stage twice; PRJ-5 shows the first date as the
    baseline, "Re-planned" and running late at once (no cache wait)."""
    proj = requests.get(f"{API}/projects", headers=admin_headers, params={"search": "Shree Ganesh Heights"}).json()[
        "items"
    ][0]
    pdoc = requests.get(f"{API}/projects/{proj['id']}", headers=admin_headers).json()
    bt = requests.get(f"{API}/blocks/{pdoc['blocks'][0]['id']}", headers=admin_headers).json()["block_type_id"]
    ft = requests.get(f"{API}/master/flat-types", headers=admin_headers, params={"page_size": 5}).json()["items"][0][
        "id"
    ]
    code = uuid.uuid4().hex[:5].upper()
    b = requests.post(f"{API}/blocks", headers={**admin_headers, "Idempotency-Key": str(uuid.uuid4())},
                      json={"project_id": proj["id"], "block_type_id": bt, "name": f"tscheck-a4t {code}", "code": f"T{code[:4]}",
                            "floors": 1, "flats_per_floor": 1, "position_flat_types": [{"position": 1, "flat_type_id": ft}]})  # fmt: skip
    assert b.status_code in (200, 201), b.text[:200]
    bid = b.json()["id"]
    stages = requests.get(f"{API}/blocks/{bid}/construction", headers=admin_headers).json()
    sid = (stages.get("stages") or stages.get("construction_stages") or [])[1]["stage_id"]
    before = [r for r in _run(admin_headers, "PRJ-5", {"towers": [bid]}).json()["rows"] if r["status"] == "Pending"]
    assert all(r["state"] == "Not yet scheduled" for r in before)
    t = date.today()
    for d in (30, 10):
        r = requests.patch(f"{API}/blocks/{bid}/construction/stages/{sid}/planned-date", headers=admin_headers,
                           json={"planned_date": (t - timedelta(days=d)).isoformat()})  # fmt: skip
        assert r.status_code == 200, r.text[:200]
    rows = _run(admin_headers, "PRJ-5", {"towers": [bid]}).json()["rows"]
    s = [r for r in rows if r["planned"]][0]
    assert (
        s["baseline"] == (t - timedelta(days=30)).isoformat() and s["planned"] == (t - timedelta(days=10)).isoformat()
    )
    assert s["state"] == "Running late" and s["delay_days"] == 30 and s["replanned"] == "Re-planned 1 time"
    assert sum(r["state"] == "Not yet scheduled" for r in rows) == len(rows) - 1


def test_headlines_prj(admin_headers):
    cards = requests.get(f"{API}/powerful/headlines", headers=admin_headers, timeout=60).json()["cards"]
    assert cards["PRJ-1"]["kind"] == "percent" and cards["PRJ-2"]["kind"] == "money"
    assert cards["PRJ-1"]["value"] == _run(admin_headers, "PRJ-1").json()["totals"]["sold_pct"]
    assert "PRJ-1" not in requests.get(f"{API}/powerful/headlines", headers=_h("accounts.ao@kkt.in")).json()["cards"]


def test_exports_with_data_sheet(admin_headers):
    for code in CODES:
        x = requests.post(
            f"{API}/powerful/prj/{code}/export/xlsx", json={"filters": {}}, headers=admin_headers, timeout=120
        )
        assert x.status_code == 200, (code, x.text[:200])
        assert "Data" in load_workbook(io.BytesIO(x.content)).sheetnames
        p = requests.post(
            f"{API}/powerful/prj/{code}/export/pdf", json={"filters": {}}, headers=admin_headers, timeout=120
        )
        assert p.status_code == 200 and p.content[:4] == b"%PDF"


def test_no_p5_with_project_statement_prj1_prj4():
    """A4-r1 REQ-863 on PRJ-1/PRJ-4: the tscheck no-P5 tester (tools/lab/seed_a4_nop5.py) has project_statement.view."""
    h = _h("tscheck.nop5@kkt.in")
    adm = _h("admin@kkt.in")
    for code in ("PRJ-1", "PRJ-4"):
        r = _run(h, code)
        assert r.status_code == 200, r.text[:200]
        d = r.json()
        text = str(d)
        assert d["account_only"] is True and "avg_rate" not in text
        assert not re.search(r"p5|cash|total deal|\bdeal\b", text, re.I), re.findall(
            r".{20}(?:p5|cash|deal).{20}", text, re.I
        )[:3]
        assert (
            d["totals"]["value_sold"] < _run(adm, code).json()["totals"]["value_sold"]
        )  # Agreement value < total deal
    assert [x["term"] for x in _run(h, "PRJ-1").json()["definitions"]][0] == "Agreement value"


def test_prj2_names_the_reconciling_item(admin_headers):
    d = _run(admin_headers, "PRJ-2").json()
    rec = d["reconciling"]
    assert rec["total"] == sum(r["amount"] for r in rec["rows"]) == d["totals"]["reconciling"]
    assert rec["text"].startswith("Classic Construction-vs-plan also counts unvoided stage bills of cancelled bookings")
    assert any(x["term"] == "Reconciling item" for x in d["definitions"])
    ao = _run(_h("accounts.ao@kkt.in"), "PRJ-2").json()["reconciling"]
    assert ao["total"] <= rec["total"] and ao["text"].endswith("Account share.")
