"""phase-bk2 (REQ-1123…1132, JRN-626/627): a refused or lost save never uses a demand, credit-note or visit number."""

import concurrent.futures as cf
import re
import uuid
from datetime import date, timedelta

import requests
from pymongo.errors import DuplicateKeyError

from services.gapless import CREDIT_NOTE, DEMAND, VISIT
from tests.test_a3_status import API, _post
from tests.test_phase_a1a_powerful import _db


def _seq(n):
    return int(re.search(r"(\d+)$", n).group(1))


def _me(h):
    return requests.get(f"{API}/auth/me", headers=h, timeout=30).json()


def test_existing_unique_indexes_make_the_row_the_allocation():
    for s in (DEMAND, CREDIT_NOTE, VISIT):
        u = [i for i in _db()[s.coll].index_information().values() if i.get("unique") and s.field in dict(i["key"])]
        assert u and dict(u[0]["key"]) == {s.field: 1, "company_id": 1}, s.coll
    assert DEMAND._clash(DuplicateKeyError("x", 11000, {"keyPattern": {"demand_number": 1, "company_id": 1}}))
    assert not DEMAND._clash(DuplicateKeyError("x", 11000, {"keyPattern": {"booking_id": 1, "installment_seq": 1}}))


def test_full_slot_uses_no_visit_number(admin_headers):
    db = _db()
    cid = _me(admin_headers)["company_id"]
    p = db.projects.find_one({"company_id": cid, "status": {"$ne": "Archived"}}, {"id": 1})
    vis = {"enabled": True, "capacity_per_slot": 1, "slot_minutes": 10, "start_time": "08:00", "end_time": "20:00",
           "min_lead_hours": 0, "max_days_ahead": 60, "visit_days": list(range(7)), "blackout_dates": []}  # fmt: skip
    db.projects.update_one({"id": p["id"]}, {"$set": {"website.site_visits": vis}})
    d = (date.today() + timedelta(days=40)).isoformat()

    def book(i):
        slot = "08:00" if i < 5 else f"09:{(i - 5) * 10:02d}"
        return _post(admin_headers, "/site-visits", {"project_id": p["id"], "date": d, "slot_start": slot,
                                                      "name": f"BK2 Test {i}", "phone": f"98760{i:05d}"})  # fmt: skip

    with cf.ThreadPoolExecutor(8) as ex:  # JRN-627: 5 on one 1-place slot + 3 open slots, all at once
        rs = list(ex.map(book, range(8)))
    ok = [r.json() for r in rs if r.status_code == 201]
    full = [r for r in rs if r.status_code == 409]
    assert len(ok) + len(full) == 8 and 3 <= len(ok) <= 4, [(r.status_code, r.text[:120]) for r in rs]
    assert all(r.json()["code"] == "SLOT_FULL" for r in full)
    mine = sorted(_seq(v["visit_number"]) for v in ok)
    assert mine == list(range(mine[0], mine[0] + len(ok))), mine  # the full-slot losers took no number
    assert all(re.fullmatch(r"SV-\d{4}-\d{4}", v["visit_number"]) for v in ok)  # format unchanged
    assert db.site_visits.count_documents({"project_id": p["id"], "date": d, "slot_start": "08:00",
                                           "status": {"$ne": "Cancelled"}}) <= 1  # fmt: skip


def test_approval_that_loses_to_a_decision_uses_no_credit_note_number(admin_headers):
    db = _db()
    cid = _me(admin_headers)["company_id"]
    open_bill = db.demands.find_one({"company_id": cid, "voided": {"$ne": True}, "status": {"$in": ["Open", "Overdue"]},
                                     "account_demand_paise": {"$gt": 100000}, "paid_paise": 0})  # fmt: skip
    b = db.bookings.find_one({"id": open_bill["booking_id"], "status": "Active"})
    tpl = db.waivers.find_one({"company_id": cid, "target.kind": "share"}) or {
        "target": {"kind": "share", "share": "Account"}
    }

    def pending():
        w = {"id": str(uuid.uuid4()), "company_id": cid, "waiver_number": f"WV-T-{uuid.uuid4().hex[:8]}",
             "booking_id": b["id"], "booking_number": b["booking_number"], "customer_id": b["customer_id"],
             "project_id": b["project_id"], "block_id": b.get("block_id"), "target": tpl["target"],
             "target_label": tpl["target"].get("label"), "amount_paise": 100, "reason": "bk2 test", "status": "Pending",
             "requested_at": "2026-12-01T00:00:00+00:00", "requested_on": "2026-12-01", "requested_by": "someone-else",
             "requested_by_name": "BK2 test", "history": []}  # fmt: skip
        db.waivers.insert_one(w)
        return w["id"]

    def cns():
        return [_seq(w["cn_number"]) for w in db.waivers.find({"company_id": cid, "cn_number": {"$type": "string"}})]

    for _ in range(3):  # JRN-626: approvals racing a rejection
        wid = pending()
        jobs = [("approve", None)] * 3 + [("reject", {"reason": "bk2 test reject"})]
        with cf.ThreadPoolExecutor(4) as ex:
            list(ex.map(lambda j, w=wid: _post(admin_headers, f"/waivers/{w}/{j[0]}", j[1] or {}), jobs))
        w = db.waivers.find_one({"id": wid})
        assert (w["status"] == "Approved") == bool(w.get("cn_number")), w["status"]
    cn = r = None
    before = max(cns() or [0])
    ctr = db.counters.find_one({"company_id": cid, "scope": "credit_note_number"}, sort=[("key", -1)]) or {}
    r = _post(admin_headers, f"/waivers/{pending()}/approve", {})
    assert r.status_code == 200, r.text
    cn = r.json()["cn_number"]
    assert _seq(cn) == max(before, ctr.get("seq", 0)) + 1  # the next credit note continues from the counter, no hole
    ns = cns()
    assert len(ns) == len(set(ns))
