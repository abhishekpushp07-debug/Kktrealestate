"""Phase A2 P4: CUS-4 KYC & Documents Readiness and CUS-5 Cancellations, Transfers, Refunds & Waivers."""

import re

import requests

from tests.conftest import BASE
from tests.test_phase_a1a_powerful import account_only_login
from tests.test_phase_a1b_r1_leak import _data_names, _walk

API = f"{BASE}/api"
PAN = re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b")
AADHAAR = re.compile(r"(?<![\w-])\d{4}\s?\d{4}\s?\d{4}(?![\w-])")  # not the digit tail of a UUID
NAME_KEYS = {"flat", "flats", "flat_no", "flat_number", "unit"}


def _run(h, code, f=None):
    r = requests.post(f"{API}/powerful/cus/{code}", json={"filters": f or {}}, headers=h, timeout=120)
    assert r.status_code == 200, r.text
    return r


def test_cus4_checklist_and_no_kyc_numbers(admin_headers):
    r = _run(admin_headers, "CUS-4")
    d = r.json()
    assert d["ties_ok"]
    assert d["items_list"][:3] == ["KYC verified", "PAN files", "Aadhaar files"]
    assert "Photo" not in " ".join(d["items_list"]) or any("Photo" in i for i in d["items_list"][3:])  # Masters only
    for x in d["rows"]:
        assert x["complete_pct"] == round(100 * x["present"] / x["required"])
        assert set(x["checks"].values()) <= {"✓", "✗"}
    for code in ("CUS-1", "CUS-2", "CUS-3", "CUS-4", "CUS-5"):
        assert not kyc_hits(_run(admin_headers, code).json()), code


def kyc_hits(x, key="") -> list:
    """Q-139: full PAN / 12-digit Aadhaar in any string value (a phone number is not an Aadhaar number)."""
    if isinstance(x, dict):
        return [h for k, v in x.items() for h in kyc_hits(v, k)]
    if isinstance(x, list):
        return [h for v in x for h in kyc_hits(v, key)]
    if isinstance(x, str) and "phone" not in key and not x.startswith("+91"):
        return PAN.findall(x) + AADHAAR.findall(x)
    return []


def says_p5(x) -> bool:
    """The word P5 anywhere except a flat's own name (another test may create a flat literally called "P5")."""
    if isinstance(x, dict):
        return any(says_p5(v) for k, v in x.items() if k not in NAME_KEYS) or any("p5" in k.lower() for k in x)
    if isinstance(x, list):
        return any(says_p5(v) for v in x)
    return isinstance(x, str) and re.search(r"\bP5\b", x) is not None


def test_cus5_ties_to_classic_cancelled_and_waiver_register(admin_headers):
    d = _run(admin_headers, "CUS-5").json()
    assert d["ties_ok"], d["ties"]
    cl = requests.get(f"{API}/reports/v3/cancelled-customers", params={"page_size": 500}, headers=admin_headers,
                      timeout=120).json()  # fmt: skip
    rows = [x for x in cl["rows"] if x["kind"] == "Cancelled"]
    t = d["totals"]
    assert t["cancellations"] == len(rows)
    assert t["refunds_owed"] == sum(x["refund_pending"] for x in rows)
    assert t["refunds_paid"] == sum(x["refund_paid"] for x in rows)
    assert t["forfeited"] == sum(x["forfeit"] for x in rows)
    assert t["transfers"] == sum(1 for x in cl["rows"] if x["kind"] == "Transferred")
    assert all(x["label"] == "Flat transfer (same customer)" and " → " in x["move"] for x in d["transfers"])
    wr = requests.get(f"{API}/reports/waiver-register", params={"from_date": "2000-01-01", "to_date": d["as_of"]},
                      headers=admin_headers, timeout=120).json()  # fmt: skip
    assert t["waivers"] == wr["totals"]["approved_paise"]
    assert all(w["approved_by"] for w in d["waivers"]) and all(r["approved_by"] for r in d["refunds"])


def test_cus45_account_only_req811_and_no_p5():
    names = _data_names()
    with account_only_login() as h:
        bad: list = []
        for code in ("CUS-4", "CUS-5"):
            _walk(_run(h, code).json(), code, names, bad)
        d = _run(h, "CUS-5").json()
        for c in d["cancellations"]:  # REQ-811: cancellation totals are not split by share in the record
            assert not {"deal", "received", "forfeited", "refund_owed", "refund_paid"} & set(c), c
        assert "forfeited" not in d["totals"]
        assert not bad, bad[:10]
        assert not says_p5(d)
