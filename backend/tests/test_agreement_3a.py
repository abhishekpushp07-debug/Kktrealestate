"""3A end to end on the private backend: P5-first stage raises, held, "Ask for full P5", the gate, override, catch-up,
registration and the old "Agreement signed" action (p5_first only — proportional bookings are unchanged)."""

import os
import sys
import uuid
from datetime import date, timedelta

import requests
from pymongo import MongoClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from services import billing_rule as BR  # noqa: E402
from tests.conftest import BASE, TEST_DB, TEST_PASSWORD, session_token  # noqa: E402
from tests.test_phase3j_api import _costed, _get, _price  # noqa: E402
from tests.test_phase3j_iter21 import _modes, _pay  # noqa: E402

API = f"{BASE}/api"
DB = MongoClient(os.environ["MONGO_URL"])[TEST_DB]


def _post(h, path, body):
    return requests.post(f"{API}{path}", json=body, headers={**h, "Idempotency-Key": uuid.uuid4().hex}, timeout=90)


def _p5_first_booking(h, p5=2925000, share=None):
    """A v2 booking switched to p5_first, re-planned on 10 / 40 / 20 / 20 (all due today) + 10 (future)."""
    f, _ = _costed(h)
    if share:  # P5 as this share of flat value + parking
        t = _get(h, f"/flat-cost/{f['id']}")["totals"]
        p5 = round((t["flat"] + t["parking"]) * share)
    cust = _get(h, "/customers?page_size=1")["items"][0]
    body = {
        "flat_id": f["id"],
        "customer_id": cust["id"],
        "booking_date": date.today().isoformat(),
        "price": _price(f, f["saleable_sqft"], p5),
        "remarks": "tscheck-3a",
        "discount_reason": "Festival offer",
    }
    r = _post(h, "/bookings", body)
    assert r.status_code in (200, 201), r.text
    bid = r.json()["id"]
    code = f"P3A{uuid.uuid4().hex[:5].upper()}"
    ins = (
        [{"seq": 1, "name": "On booking", "percent": 10, "trigger_type": "ON_BOOKING"}]
        + [
            {"seq": i, "name": f"Stage {i}", "percent": p, "trigger_type": "DAYS_AFTER_BOOKING", "trigger_days": 0}
            for i, p in ((2, 40), (3, 20), (4, 20))
        ]
        + [{"seq": 5, "name": "Possession", "percent": 10, "trigger_type": "ON_DATE", "trigger_date": "2099-01-01"}]
    )
    plan = _post(h, "/master/payment-plans", {"name": f"3A {code}", "code": code, "installments": ins})
    assert plan.status_code in (200, 201), plan.text
    a = {"payment_plan_id": plan.json()["id"], "project_id": f["project_id"], "block_id": f["block_id"]}
    assert _post(h, "/payment-plan-assignments", a).status_code in (200, 201)
    DB.bookings.update_one({"id": bid}, {"$set": {"billing_rule": "p5_first"}})  # as if the project ran p5_first
    r = _post(h, f"/bookings/{bid}/payment-plan", {"payment_plan_id": plan.json()["id"], "reason": "3A test plan"})
    assert r.status_code == 200, r.text
    return _get(h, f"/bookings/{bid}")


def _plan_bills(bid):
    q = {"booking_id": bid, "voided": {"$ne": True}}
    return sorted(DB.demands.find(q, {"_id": 0}), key=lambda d: d["installment_seq"])


def test_stage_raises_follow_p5_first_and_hold(admin_headers):
    h = admin_headers
    b = _p5_first_booking(h)
    A, P = b["account_agreed_paise"], b["cash_agreed_paise"]
    bills = [d for d in _plan_bills(b["id"]) if d["trigger_type"] != "MANUAL"]
    marks = DB.bookings.find_one({"id": b["id"]}).get("stage_markers") or []
    assert sorted([d["cumulative_percent"] for d in bills] + [m["cumulative_percent"] for m in marks]) == [
        10,
        50,
        70,
        90,
    ]
    assert all(d["total_demand_paise"] > 0 for d in bills)
    bc = ba = 0
    for d in bills:
        dc, da, _ = BR.step(A, P, d["cumulative_percent"], False, bc, ba)
        assert (d["cash_demand_paise"], d["account_demand_paise"]) == (dc, da), d["installment_name"]
        bc, ba = bc + dc, ba + da
    assert ba <= BR.cap(A) and bc == min(P, bc)
    card = _get(h, f"/bookings/{b['id']}/agreement")
    assert card["rule"] == "p5_first" and card["status"] == "Not ready"
    assert card["held_paise"] == BR.pct_of(A + P, 90) - bc - ba > 0
    gst = next(l for l in _get(h, f"/bookings/{b['id']}")["other_charges"] if l["code"] == "AGR_GST")
    assert gst["demanded_paise"] == BR.gst_target(gst["total_paise"], ba, A)  # GST follows the Account billed


def test_gate_override_and_catch_up(admin_headers):
    h = admin_headers
    b = _p5_first_booking(h)
    paper = DB.files.find_one({"company_id": b["company_id"], "is_active": {"$ne": False}}, {"_id": 0, "id": 1})
    body = {"signed_on": date.today().isoformat(), "paper_file_ids": [paper["id"]]}
    sales = {"Authorization": f"Bearer {session_token('sales@kkt.in', TEST_PASSWORD)}"}
    r = _post(sales, f"/bookings/{b['id']}/agreement", body)
    assert r.status_code == 409 and r.json()["code"] == "P5_LEFT", r.text
    r = _post(sales, f"/bookings/{b['id']}/agreement", {**body, "override_reason": "owner said so"})
    assert r.status_code == 403 and r.json()["code"] == "P5_LEFT", r.text
    held = _get(h, f"/bookings/{b['id']}/agreement")["held_paise"]
    prev = _post(
        h, f"/bookings/{b['id']}/agreement", {**body, "override_reason": "Bank loan sanctioned", "preview": True}
    )
    assert prev.json()["catch_up_account_paise"] == held and prev.json()["p5_bill_paise"] == 0, prev.text
    r = _post(h, f"/bookings/{b['id']}/agreement", {**body, "override_reason": "Bank loan sanctioned"})
    assert r.status_code == 200 and r.json()["status"] == "Signed (override)" and len(r.json()["bills"]) == 1, r.text
    assert _post(h, f"/bookings/{b['id']}/agreement", {**body, "override_reason": "again"}).status_code == 409
    card = _get(h, f"/bookings/{b['id']}/agreement")
    assert card["held_paise"] == 0 and card["status"] == "Signed (override)"
    assert (
        card["account_billed_paise"]
        == BR.pct_of(b["account_agreed_paise"] + b["cash_agreed_paise"], 90) - card["p5_billed_paise"]
    )
    audit = DB.audit_logs.find_one({"entity_id": b["id"], "action": "booking.agreement_overridden"})
    assert audit and audit["after"]["agreement"]["override"]["reason"] == "Bank loan sanctioned"
    reg = {"registered_on": date.today().isoformat(), "registration_no": "REG-3A-1", "paid_by": "Customer"}
    r = _post(h, f"/bookings/{b['id']}/agreement/registration", reg)
    assert r.status_code == 200 and _get(h, f"/bookings/{b['id']}/agreement")["status"] == "Registered", r.text


def test_ask_full_p5_then_ready_then_signed(admin_headers):
    h = admin_headers
    b = _p5_first_booking(h, p5=4425000)  # P5 larger than 90 % of the deal leaves P5 unbilled before the agreement
    card = _get(h, f"/bookings/{b['id']}/agreement")
    left = card["p5_net_paise"] - card["p5_billed_paise"]
    due = (date.today() + timedelta(days=7)).isoformat()
    if left > 0:
        p = _post(h, f"/bookings/{b['id']}/agreement/ask-p5", {"due_date": due, "preview": True}).json()
        assert p["cash_paise"] == left and p["account_paise"] == 0
        r = _post(h, f"/bookings/{b['id']}/agreement/ask-p5", {"due_date": due})
        assert r.status_code == 200, r.text
        again = _post(h, f"/bookings/{b['id']}/agreement/ask-p5", {"due_date": due})
        assert again.status_code == 409 and again.json()["code"] == "ALREADY_ASKED", again.text
    assert _get(h, f"/bookings/{b['id']}/agreement")["p5_billed_paise"] == card["p5_net_paise"]
    r = _pay(h, b, _modes(h)["CASH"], b["cash_agreed_paise"] // 100, allocation="auto")
    assert r.status_code in (200, 201), r.text
    card = _get(h, f"/bookings/{b['id']}/agreement")
    assert card["status"] == "Ready for agreement" and card["p5_left_paise"] == 0, card
    # the old "Agreement signed" action goes through the same gate: no signed copy → refused (REQ-535)
    r = _post(h, f"/bookings/{b['id']}/agreement-signed", {"mode": "In person"})
    assert r.status_code == 422, r.text
    assert _get(h, f"/bookings/{b['id']}/agreement")["status"] == "Ready for agreement"


def test_proportional_booking_old_action_unchanged(admin_headers):
    b = DB.bookings.find_one({"status": "Active", "billing_rule": "proportional"}, {"_id": 0, "id": 1})
    card = _get(admin_headers, f"/bookings/{b['id']}/agreement")
    assert card["rule"] == "proportional" and card["held_paise"] == 0 and not card["can_ask_full_p5"]


def test_agreement_desk_json_excel_pdf(admin_headers):
    r = requests.get(f"{API}/bookings/agreement-desk/list", headers=admin_headers, timeout=60)
    assert r.status_code == 200, r.text
    d = r.json()
    assert set(d["counts"]) == {"Not ready", "Ready for agreement", "Signed", "Signed (override)", "Registered"}
    assert d["total"] == len(d["items"]) and d["held_total_paise"] >= 0
    for row in d["items"]:
        assert row["held_paise"] >= 0 and isinstance(row["alerts"], list)
        if row["rule"] != BR.P5_FIRST:
            assert row["held_paise"] == 0
    one = requests.get(
        f"{API}/bookings/agreement-desk/list", params={"status": "Not ready"}, headers=admin_headers, timeout=60
    ).json()
    assert all(x["status"] == "Not ready" for x in one["items"])
    x = requests.get(
        f"{API}/bookings/agreement-desk/list", params={"format": "xlsx"}, headers=admin_headers, timeout=60
    )
    assert x.status_code == 200 and x.content[:2] == b"PK"
    p = requests.get(f"{API}/bookings/agreement-desk/list", params={"format": "pdf"}, headers=admin_headers, timeout=60)
    assert p.status_code == 200 and p.content[:4] == b"%PDF"


def test_p5_first_ledger_orders_are_the_bills_raised(admin_headers):
    """The ledger's order raised for a p5_first booking = Σ its bills (not plan % × share): two-sided law holds."""
    b = _p5_first_booking(admin_headers)
    s = DB.bookings.find_one({"id": b["id"]}, {"summary": 1})["summary"]
    bills = _plan_bills(b["id"])
    assert s["cash_order_raised_paise"] == sum(d["cash_demand_paise"] for d in bills)
    assert s["account_order_raised_paise"] == sum(d["account_demand_paise"] for d in bills)
    assert s["total_udhar_paise"] - s["total_jama_paise"] == s["outstanding_paise"] - s["advance_paise"]


def _paper(b):
    return DB.files.find_one({"company_id": b["company_id"], "is_active": {"$ne": False}}, {"_id": 0, "id": 1})["id"]


def test_stage_with_nothing_to_bill_is_a_marker_not_a_zero_bill(admin_headers):
    """P5 ≈ 60 % of the deal: P5 is fully billed by 70 %, Account sits at its cap, so the 90 % stage bills nothing."""
    h = admin_headers
    b = _p5_first_booking(h, share=0.6)
    A, P = b["account_agreed_paise"], b["cash_agreed_paise"]
    live = _plan_bills(b["id"])
    assert all(d["total_demand_paise"] > 0 for d in live), [d["total_demand_paise"] for d in live]
    doc = DB.bookings.find_one({"id": b["id"]})
    assert [m["installment_seq"] for m in doc["stage_markers"]] == [4] and doc["raised_percent"] == 90
    assert not DB.demands.find_one({"booking_id": b["id"], "installment_seq": 4})  # no ₹0 bill, no number
    bc, ba = sum(d["cash_demand_paise"] for d in live), sum(d["account_demand_paise"] for d in live)
    card = _get(h, f"/bookings/{b['id']}/agreement")
    assert bc == P and ba == BR.cap(A) and card["held_paise"] == BR.pct_of(A + P, 90) - bc - ba > 0
    sched = {r["seq"]: r for r in _get(h, f"/bookings/{b['id']}/schedule")["items"]}
    assert sched[4]["status"] == "Held until agreement" and sched[5]["status"] == "Not yet due"
    queued = {i for q in DB.letter_queue.find({"booking_id": b["id"]}) for i in q.get("demand_ids") or []}
    real = {d["id"] for d in DB.demands.find({"booking_id": b["id"], "total_demand_paise": {"$gt": 0}}, {"id": 1})}
    assert queued <= real  # letters only for real (non-₹0) bills
    s = DB.bookings.find_one({"id": b["id"]}, {"summary": 1})["summary"]
    assert s["total_udhar_paise"] - s["total_jama_paise"] == s["outstanding_paise"] - s["advance_paise"]
    # re-running the raise is idempotent: no second marker, no new bill
    r = _post(h, f"/bookings/{b['id']}/agreement/ask-p5", {"due_date": date.today().isoformat(), "preview": True})
    assert r.status_code == 409  # P5 already fully billed: nothing to ask
    assert len(DB.bookings.find_one({"id": b["id"]})["stage_markers"]) == 1
    # after the agreement the catch-up bills exactly the held amount; the marker stays a marker
    r = _post(
        h,
        f"/bookings/{b['id']}/agreement",
        {"signed_on": date.today().isoformat(), "paper_file_ids": [_paper(b)], "override_reason": "3A test"},
    )
    assert r.status_code == 200, r.text
    assert _get(h, f"/bookings/{b['id']}/agreement")["held_paise"] == 0


def test_plan_change_revision_keep_the_agreement(admin_headers):
    """The agreement is a legal fact: a plan change or a price revision on an agreed p5_first booking keeps it, and the
    re-raised bills follow agreed targets (billed == s × D, nothing held)."""
    h = admin_headers
    b = _p5_first_booking(h)
    body = {"signed_on": date.today().isoformat(), "paper_file_ids": [_paper(b)], "override_reason": "Bank loan"}
    assert _post(h, f"/bookings/{b['id']}/agreement", body).status_code == 200
    signed = DB.bookings.find_one({"id": b["id"]})["plan_acceptance"]["marked_at"]
    A0 = b["account_agreed_paise"]
    code = f"P3B{uuid.uuid4().hex[:5].upper()}"
    ins = [{"seq": 1, "name": "On booking", "percent": 30, "trigger_type": "ON_BOOKING"}] + [
        {"seq": 2, "name": "Later", "percent": 70, "trigger_type": "ON_DATE", "trigger_date": "2099-01-01"}
    ]
    plan = _post(h, "/master/payment-plans", {"name": f"3A {code}", "code": code, "installments": ins}).json()
    a = {"payment_plan_id": plan["id"], "project_id": b["project_id"], "block_id": b["block_id"]}
    assert _post(h, "/payment-plan-assignments", a).status_code in (200, 201)
    r = _post(h, f"/bookings/{b['id']}/payment-plan", {"payment_plan_id": plan["id"], "reason": "customer asked"})
    assert r.status_code == 200, r.text
    doc = DB.bookings.find_one({"id": b["id"]})
    assert doc["plan_acceptance"]["marked_at"] == signed and doc["agreement"]["status"] == "Signed"
    card = _get(h, f"/bookings/{b['id']}/agreement")
    D = b["account_agreed_paise"] + b["cash_agreed_paise"]
    assert card["status"] == "Signed (override)" and card["held_paise"] == 0
    assert card["p5_billed_paise"] + card["account_billed_paise"] == BR.pct_of(D, 30)
    gst = next(l for l in _get(h, f"/bookings/{b['id']}")["other_charges"] if l["code"] == "AGR_GST")
    assert gst["demanded_paise"] == BR.gst_target(gst["total_paise"], card["account_billed_paise"], A0)  # rewound
    # price revision on the agreed booking: agreement kept, still nothing held
    rev = {
        "cash_agreed": b["cash_agreed_paise"] / 100 - 50000,
        "account_agreed": b["account_agreed_paise"] / 100 + 50000,
        "reason": "3A revision test",
    }
    r = _post(h, f"/bookings/{b['id']}/agreement-revisions", rev)
    assert r.status_code in (200, 201), r.text
    card = _get(h, f"/bookings/{b['id']}/agreement")
    assert card["status"] == "Signed (override)" and card["held_paise"] == 0
    assert DB.bookings.find_one({"id": b["id"]})["plan_acceptance"]["marked_at"] == signed
    # flat transfer on the agreed booking (same agreement): agreement kept, nothing held
    f2, _ = _costed(h)
    r = _post(
        h,
        f"/bookings/{b['id']}/transfer",
        {"new_flat_id": f2["id"], "reason": "3A transfer test", "price_handling": "keep_agreement"},
    )
    assert r.status_code in (200, 201), r.text
    card = _get(h, f"/bookings/{b['id']}/agreement")
    assert card["status"] == "Signed (override)" and card["held_paise"] == 0
    assert DB.bookings.find_one({"id": b["id"]})["plan_acceptance"]["marked_at"] == signed


def test_home_loan_before_agreement_warns_never_blocks(admin_headers):
    """JRN-313: Loan Disbursement on a p5_first booking not yet signed → amber warning (preview + post); others none."""
    h, m = admin_headers, _modes(admin_headers)
    b = _p5_first_booking(h)
    prev = lambda bid, code: _post(  # noqa: E731
        h, "/payments/allocation-preview", {"booking_id": bid, "amount": 1000, "payment_mode_id": m[code]}
    ).json()
    w = prev(b["id"], "LOAN_DISBURSEMENT").get("warnings") or []
    assert [x["code"] for x in w] == ["HOME_LOAN_BEFORE_AGREEMENT"] and w[0]["tone"] == "amber"
    assert not prev(b["id"], "NEFT_RTGS").get("warnings")
    prop = DB.bookings.find_one({"status": "Active", "billing_rule": "proportional"}, {"_id": 0, "id": 1})
    assert not prev(prop["id"], "LOAN_DISBURSEMENT").get("warnings")
    r = _pay(
        h,
        b,
        m["LOAN_DISBURSEMENT"],
        1000,
        instrument={"number": "LN123", "bank_name": "SBI"},
        bank_account_id=_get(h, "/master/bank-accounts")["items"][0]["id"],
    )
    assert r.status_code in (200, 201), r.text
    assert "HOME_LOAN_BEFORE_AGREEMENT" in [x["code"] for x in r.json().get("warnings") or []]
    al = _get(h, f"/bookings/{b['id']}/agreement").get("alerts") or []
    assert all("Account above 10 %" not in a["text"] or a["text"].endswith("allowed, noted") for a in al)
