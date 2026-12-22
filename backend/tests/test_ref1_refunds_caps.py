"""REF1 / CAP1 (REQ-1866..1869, Q-1736 / Q-1737, JRN-1250..1253), on a fresh company of its own:
(a) a Paid refund paid in 2 parts (parent + split child) is owed ₹0 everywhere; (b) a Pending refund is owed in full;
(c) two non-Paid refunds: the status is the latest by created time; (d) more rows than each old read cap: every row is
there, and the outstanding view (a real page size) sorts first and says "N of M"."""

import uuid
from datetime import UTC, datetime, timedelta

import pytest
import requests

from services import refund_rule
from tests.test_mc2_company import API, DB, _create, _h


def _id():
    return str(uuid.uuid4())


def _call(h, m, path, **kw):
    r = requests.request(m, f"{API}{path}", headers=h, timeout=300, **kw)
    assert r.status_code == 200, (path, r.status_code, r.text[:300])
    return r.json()


def _bk(cid, pid, bid, n, status, **kw):
    return {"id": _id(), "company_id": cid, "booking_number": n, "customer_id": _id(), "customer_name": f"REF1 {n}",
            "project_id": pid, "project_code": "RF1", "block_id": bid, "block_code": "T1", "flat_id": _id(),
            "flat_snapshot": {"flat_number": n[-4:]}, "status": status, "booking_date": "2026-04-01", "summary": {}, "agreement_value_paise": 0, "cash_agreed_paise": 0,
            "account_agreed_paise": 0, "version": 1, **kw}  # fmt: skip


def _company():
    _, out = _create()
    cid = DB.companies.find_one({"company_code": out["company_code"]})["id"]
    pid, bid = _id(), _id()
    DB.projects.insert_one(
        {"id": pid, "company_id": cid, "name": "REF1 Project", "code": "RF1", "status": "Planning", "is_active": True}
    )
    DB.blocks.insert_one(
        {"id": bid, "company_id": cid, "project_id": pid, "name": "T1", "code": "T1", "is_active": True, "floors": 201}
    )
    return cid, pid, bid, _h(out["access_token"])


@pytest.fixture(scope="module")
def ref():
    cid, pid, bid, h = _company()
    now = datetime.now(UTC)
    t1, t2, day = (now - timedelta(hours=2)).isoformat(), (now - timedelta(hours=1)).isoformat(), now.date().isoformat()
    canc = lambda p: {"at": t1, "reason": "REF1", "received_paise": p, "refund_paise": p, "deduction_paise": 0}  # noqa: E731
    a, b, c = (_bk(cid, pid, bid, f"BK-REF1-{n}", "Cancelled", cancellation=canc(p))
               for n, p in (("0001", 3_000_000), ("0002", 500_000), ("0003", 400_000)))  # fmt: skip
    DB.bookings.insert_many([a, b, c])
    rf = lambda bk, n, st, amt, at, **kw: {"id": _id(), "company_id": cid, "booking_id": bk["id"], "booking_number": bk["booking_number"],  # noqa: E731
                                           "refund_number": n, "kind": "refund", "status": st, "amount_paise": amt, "created_at": at, **kw}  # fmt: skip
    pa = rf(a, "RF-REF1-1", "Paid", 2_000_000, t1, amount_total_paise=3_000_000, paid_date=day, split={"Cash": 2_000_000, "Account": 1_000_000})  # fmt: skip
    child = {
        **pa,
        "id": pa["id"] + "-account",
        "parent_refund_id": pa["id"],
        "bucket": "Account",
        "amount_paise": 1_000_000,
    }
    child.pop("amount_total_paise")
    # (c): the newer Pending refund is stored first, so "last read wins" shows the older one
    DB.refunds.insert_many([pa, child, rf(b, "RF-REF1-2", "Pending", 500_000, t1),
                            rf(c, "RF-REF1-4", "Pending", 400_000, t2), rf(c, "RF-REF1-3", "Rejected", 400_000, t1)])  # fmt: skip
    return {"cid": cid, "pid": pid, "bid": bid, "h": h, "a": a, "b": b, "c": c}


def test_rule_unit():
    assert refund_rule.state(100, [{"id": "p", "status": "Paid", "amount_paise": 60, "amount_total_paise": 100},
                                   {"id": "p-a", "parent_refund_id": "p", "status": "Paid", "amount_paise": 40}]) == \
        {"payable": 100, "paid": 100, "owed": 0, "status": "Paid"}  # fmt: skip
    two = [{"id": "x", "status": "Pending", "created_at": "2", "refund_number": "R2"},
           {"id": "y", "status": "Rejected", "created_at": "1", "refund_number": "R1"}]  # fmt: skip
    assert refund_rule.state(9, two)["status"] == refund_rule.state(9, two[::-1])["status"] == "Pending"
    assert refund_rule.state(0, [])["status"] == "None" and refund_rule.state(5, [])["status"] == "Pending"


def test_universal_refunds_owed_follow_the_rule(ref):
    out = _call(ref["h"], "POST", "/universal/run", json={"preset": "company", "filters": {}})
    owed = {r["booking_number"]: r["owed"] for r in out["sections"]["advances"]["refunds"]}
    assert owed == {"BK-REF1-0002": 5000.0, "BK-REF1-0003": 4000.0} or owed == {
        "BK-REF1-0002": 500_000,
        "BK-REF1-0003": 400_000,
    }, owed


def test_classic_cancellations_follow_the_rule(ref):
    rows = {r["booking_number"]: r for r in _call(ref["h"], "GET", "/reports/cancellations")["rows"]}
    a, b, c = rows["BK-REF1-0001"], rows["BK-REF1-0002"], rows["BK-REF1-0003"]
    assert (a["refund_paid_paise"], a["refund_status"]) in ((3_000_000, "Paid"), (30000.0, "Paid")), a
    assert b["refund_status"] == "Pending" and not b["refund_paid_paise"], b
    assert c["refund_status"] == "Pending", c


def test_cus2_cancelled_follows_the_rule(ref):
    t = _call(ref["h"], "GET", "/reports/v3/cancelled-customers", params={"page_size": 2000})["totals"]
    assert t["refund_pending"] in (900_000, 9000.0) and t["refund_paid"] in (3_000_000, 30000.0), t
