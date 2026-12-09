"""phase-bk3 (REQ-1321…1326, JRN-776/777): customer, lead, refund, waiver and service-request numbers are taken by the
insert itself (services/gapless.py, as BK2), so a refused or failed save never uses a number."""

import concurrent.futures as cf
import random
import re

import requests
from pymongo.errors import DuplicateKeyError

from tests.test_a3_status import API, _post
from tests.test_phase_a1a_powerful import _db

SERIES = {"customers": "customer_code", "leads": "lead_number", "refunds": "refund_number", "waivers": "waiver_number",
          "service_requests": "ticket_number"}  # fmt: skip


def _seq(n: str) -> int:
    return int(re.search(r"(\d+)$", n).group(1))


def _lead(h: dict, phone: str, name: str = "BK3 Test") -> requests.Response:
    return _post(h, "/leads", {"name": name, "phone": phone})


def _phone() -> str:
    return f"9{random.randint(100000000, 999999999)}"


def _other() -> dict:
    r = requests.post(
        f"{API}/auth/staff/login", json={"code": "TS7101", "phone": "9876571001", "pin": "582913"}, timeout=30
    )
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_each_series_has_its_per_company_unique_index():
    for coll, field in SERIES.items():
        keys = [dict(i["key"]) for i in _db()[coll].index_information().values() if i.get("unique")]
        assert any(field in k and "company_id" in k for k in keys), coll


def test_a_failed_lead_save_uses_no_lead_number(admin_headers):
    db = _db()
    db.leads.delete_many({"name": "BK3 Force"})
    db.leads.create_index([("company_id", 1), ("name", 1)], unique=True, name="bk3_force",
                          partialFilterExpression={"name": "BK3 Force"})  # fmt: skip
    try:
        a = _lead(admin_headers, _phone(), "BK3 Force")
        assert a.status_code in (200, 201), a.text
        assert (
            _lead(admin_headers, _phone(), "BK3 Force").status_code >= 400
        )  # forced DuplicateKeyError, not a number clash
        c = _lead(admin_headers, _phone())
        assert _seq(c.json()["lead_number"]) == _seq(a.json()["lead_number"]) + 1, (
            a.json()["lead_number"],
            c.json()["lead_number"],
        )
    finally:
        db.leads.drop_index("bk3_force")
        db.leads.delete_many({"name": "BK3 Force"})


def test_20_leads_at_once_take_20_consecutive_numbers(admin_headers):
    with cf.ThreadPoolExecutor(20) as ex:
        rs = list(ex.map(lambda _: _lead(admin_headers, _phone()), range(20)))
    got = sorted(_seq(r.json()["lead_number"]) for r in rs if r.status_code in (200, 201))
    assert len(got) == 20 and got == list(range(got[0], got[0] + 20)), got


def test_two_companies_count_their_own_lead_numbers(admin_headers):
    other = _other()
    jobs = [admin_headers] * 6 + [other] * 6
    with cf.ThreadPoolExecutor(12) as ex:
        rs = list(ex.map(lambda h: (h is other, _lead(h, _phone())), jobs))
    for mine in (False, True):
        got = sorted(_seq(r.json()["lead_number"]) for o, r in rs if o == mine and r.status_code in (200, 201))
        assert len(got) == 6 and got == list(range(got[0], got[0] + 6)), (mine, got)


def test_a_number_clash_is_told_apart_from_other_unique_rules():
    from services.gapless import CUSTOMER, LEAD, REFUND, SERVICE_REQUEST, WAIVER

    for s in (CUSTOMER, LEAD, REFUND, SERVICE_REQUEST, WAIVER):
        assert (s.coll, s.field) in SERIES.items()
        assert s._clash(DuplicateKeyError("x", 11000, {"keyPattern": {s.field: 1, "company_id": 1}}))
        assert not s._clash(DuplicateKeyError("x", 11000, {"keyPattern": {"phone": 1, "company_id": 1}}))


def test_no_numbered_series_left_on_take_then_insert():
    """BK3 theme: outside services/numbering.py no code takes a number before its save (generate_number)."""
    import pathlib
    import re

    root = pathlib.Path(__file__).resolve().parents[1]
    hits = [
        f"{p.relative_to(root)}:{i}"
        for d in ("routers", "services", "reports_powerful")
        for p in sorted((root / d).rglob("*.py"))
        if p.name != "numbering.py"
        for i, line in enumerate(p.read_text().splitlines(), 1)
        if re.search(r"\bgenerate_number\(", line)
    ]
    assert not hits, hits
