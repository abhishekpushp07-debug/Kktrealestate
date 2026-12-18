"""Phase A2 P5: Q-138 P5 leak scan and Q-139 KYC scan over CUS-1…5 (JSON, drills, PDF text, Excel cells), and the
Q-137 tie-out matrix (project × tower × share × customer type) against FIN-1 / FIN-3."""

import io
import json

import pypdf
import requests
from openpyxl import load_workbook

from tests.conftest import BASE
from tests.test_phase_a1a_powerful import account_only_login
from tests.test_phase_a1b_r1_leak import _data_names, _walk
from tests.test_phase_a2_cus45 import kyc_hits

API = f"{BASE}/api"
CODES = ("CUS-1", "CUS-2", "CUS-3", "CUS-4", "CUS-5")


def _post(h, path, body):
    r = requests.post(f"{API}/powerful/cus/{path}", json=body, headers=h, timeout=300)
    assert r.status_code == 200, r.text[:300]
    return r


def _files(h, code, f) -> list[str]:
    pdf = _post(h, f"{code}/export/pdf", {"filters": f})
    out = [p.extract_text() or "" for p in pypdf.PdfReader(io.BytesIO(pdf.content)).pages]
    out += [str(v) for v in (pypdf.PdfReader(io.BytesIO(pdf.content)).metadata or {}).values()]
    wb = load_workbook(io.BytesIO(_post(h, f"{code}/export/xlsx", {"filters": f}).content))
    out += wb.sheetnames + [str(wb.properties.title)]
    return out + [
        str(c) for ws in wb.worksheets for row in ws.iter_rows(values_only=True) for c in row if c is not None
    ]


def _first_project(h) -> str:
    return requests.get(f"{API}/powerful/meta", headers=h, timeout=60).json()["projects"][0]["id"]


def test_account_only_cus_carries_no_p5_and_no_kyc_number():
    names, bad, kyc = _data_names(), [], []
    with account_only_login() as h:
        fs = [{}, {"as_of": "2026-03-31"}, {"projects": [_first_project(h)]}]
        for code in CODES:
            for f in fs:
                r = _post(h, code, {"filters": f}).json()
                _walk(r, f"{code}{json.dumps(f)}", names, bad)
                kyc += kyc_hits(r)
            if code == "CUS-1":
                for c in r["customers"][:5]:
                    d = _post(h, "CUS-1/drill", {"filters": {}, "by": "customer", "id": c["customer_id"]}).json()
                    _walk(d, f"CUS-1 timeline {c['code']}", names, bad)
            files = _files(h, code, {})
            _walk(files, f"{code} files", names, bad)
            kyc += kyc_hits([x for x in files if "+91" not in x])
    assert not bad, bad[:20]
    assert not kyc, kyc[:5]


def test_full_access_files_carry_no_kyc_number(admin_headers):
    for code in CODES:
        assert not kyc_hits([x for x in _files(admin_headers, code, {}) if "+91" not in x]), code


def test_tie_out_matrix_project_tower_share_type(admin_headers):
    meta = requests.get(f"{API}/powerful/meta", headers=admin_headers, timeout=60).json()
    p = meta["projects"][0]["id"]
    towers = [t["id"] for t in meta["towers"] if t.get("project_id") == p][:2] or [meta["towers"][0]["id"]]
    cells = [{}, {"projects": [p]}, *[{"projects": [p], "towers": [t]} for t in towers]]
    cells += [c | {"customer_type": [k]} for c in cells[:2] for k in ("Regular", "Family")]
    bad = []
    with account_only_login() as ao:
        for who, h in (("admin", admin_headers), ("accounts.ao", ao)):
            for f in cells:
                for _ in range(6):  # the suite writes in parallel: a pair only counts if it differs on a still DB
                    pairs = _pairs(h, f)
                    if all(x[1] == x[2] for x in pairs):
                        break
                bad += [(who, f, *x) for x in pairs if x[1] != x[2]]
    assert not bad, bad[:10]


def _pairs(h, f) -> list:
    c1, c3 = (_post(h, c, {"filters": f}).json() for c in ("CUS-1", "CUS-3"))
    f1 = requests.post(f"{API}/powerful/fin/FIN-1", json={"filters": f}, headers=h, timeout=120).json()
    f3 = requests.post(f"{API}/powerful/fin/FIN-3", json={"filters": f}, headers=h, timeout=120).json()
    pairs = [("CUS-1 due", c1["totals"]["due"], f1["totals"]["due"]),
                         ("CUS-1 advance", c1["totals"]["advance"], f1["totals"]["advance"]),
                         ("CUS-1 net", c1["totals"]["net"], f1["totals"]["net"]),
                         ("CUS-3 call-now", c3["totals"]["call_now_amount"], f3["totals"]["overdue"]),
                         ("CUS-3 due", c3["totals"]["due"], f3["totals"]["due"])]  # fmt: skip
    for code in ("CUS-2", "CUS-4", "CUS-5"):
        pairs.append((f"{code} ties", _post(h, code, {"filters": f}).json()["ties_ok"], True))
    return pairs
