"""3P-D (REQ-585…588): stage complete → dues, P5-first. The Olive example on the pure rule, then the chain end to end."""

import uuid
from datetime import date

import pytest
import requests

from services import billing_rule as BR
from tests.flat_claims import own_flats
from tests.test_agreement_3a import API, DB, _plan_bills, _post
from tests.test_phase3j_api import _get, _owner_cost, _price

L = 100_000_00  # ₹1 L in paise


def test_olive_example_on_the_rule():
    A, P = 40 * L, 60 * L  # ₹1 Cr: Account ₹40 L, P5 ₹60 L
    bc = ba = 0
    out = []
    for s in (10, 20, 40):  # booking 10 %, Casting +10 %, Slab 1 +20 %
        dc, da, _ = BR.step(A, P, s, False, bc, ba)
        bc, ba = bc + dc, ba + da
        out.append((dc, da))
    assert out == [(6 * L, 4 * L), (10 * L, 0), (20 * L, 0)]
    assert BR.gst_target(pct := 40_000_00, 4 * L, A) == 4_000_00 and pct  # GST ₹4,000 on Account ₹4,00,000
    assert BR.step(A, P, 40, False, bc, ba)[:2] == (0, 0)  # re-save the same stage → nothing new


def test_stage_complete_raises_p5_first_dues_end_to_end(admin_headers):
    h = admin_headers
    f = own_flats(API, h, 1)[0]  # its own tower: completing stages here never touches a shared demo tower
    assert requests.put(f"{API}/flat-cost/{f['id']}", json=_owner_cost(h), headers=h, timeout=30).status_code == 200
    stages = [s for s in _get(h, f"/blocks/{f['block_id']}/construction")["stages"] if s["status"] != "Completed"]
    if len(stages) < 2:
        pytest.skip("tower has fewer than 2 pending stages")
    s1, s2 = stages[0]["stage_id"], stages[1]["stage_id"]
    code = f"P3P{uuid.uuid4().hex[:5].upper()}"
    ins = [
        {"seq": 1, "name": "On booking", "percent": 10, "trigger_type": "ON_BOOKING"},
        {"seq": 2, "name": "Casting", "percent": 10, "trigger_type": "ON_STAGE", "trigger_stage_id": s1},
        {"seq": 3, "name": "Slab 1", "percent": 20, "trigger_type": "ON_STAGE", "trigger_stage_id": s2},
        {"seq": 4, "name": "Possession", "percent": 60, "trigger_type": "ON_DATE", "trigger_date": "2099-01-01"},
    ]
    plan = _post(h, "/master/payment-plans", {"name": f"tscheck-3p {code}", "code": code, "installments": ins})
    assert plan.status_code in (200, 201), plan.text
    pa = {"payment_plan_id": plan.json()["id"], "project_id": f["project_id"], "block_id": f["block_id"]}
    assert _post(h, "/payment-plan-assignments", pa).status_code in (200, 201)
    cust = _get(h, "/customers?page_size=1")["items"][0]
    body = {"flat_id": f["id"], "customer_id": cust["id"], "booking_date": date.today().isoformat(),
            "price": _price(f, f["saleable_sqft"], 2925000), "remarks": "tscheck-3p", "discount_reason": "Festival offer"}  # fmt: skip
    r = _post(h, "/bookings", body)
    assert r.status_code in (200, 201), r.text
    bid = r.json()["id"]
    DB.bookings.update_one({"id": bid}, {"$set": {"billing_rule": "p5_first"}})
    assert (
        _post(
            h, f"/bookings/{bid}/payment-plan", {"payment_plan_id": plan.json()["id"], "reason": "3P stage chain"}
        ).status_code
        == 200
    )
    b = _get(h, f"/bookings/{bid}")
    A, P = b["account_agreed_paise"], b["cash_agreed_paise"]

    def bills():
        return [(d["installment_seq"], d["cash_demand_paise"], d["account_demand_paise"])
                for d in _plan_bills(bid) if d["trigger_type"] != "MANUAL"]  # fmt: skip

    def expect(cum):
        bc = ba = 0
        out = []
        for seq, s in cum:
            dc, da, _ = BR.step(A, P, s, False, bc, ba)
            bc, ba = bc + dc, ba + da
            if dc + da:
                out.append((seq, dc, da))
        return out

    assert bills() == expect([(1, 10)])
    today = date.today().isoformat()
    assert (
        _post(h, f"/blocks/{f['block_id']}/construction/stage", {"stage_id": s1, "completed_on": today}).status_code
        == 200
    )
    assert bills() == expect([(1, 10), (2, 20)])
    again = _post(h, f"/blocks/{f['block_id']}/construction/stage", {"stage_id": s1, "completed_on": today})
    assert bills() == expect([(1, 10), (2, 20)]), again.text  # re-save: no double bill
    assert (
        _post(h, f"/blocks/{f['block_id']}/construction/stage", {"stage_id": s2, "completed_on": today}).status_code
        == 200
    )
    assert bills() == expect([(1, 10), (2, 20), (3, 40)])
    assert all(c + a > 0 for _, c, a in bills())  # never a ₹0 bill
    # REQ-588: Payment dues (ERP schedule) and the customer portal schedule show the same raised amounts
    from services.dues_engine import schedule

    erp = {r["seq"]: (r["cash_expected_paise"], r["account_expected_paise"]) for r in _get(h, f"/bookings/{bid}/schedule")["items"]}  # fmt: skip
    bk = DB.bookings.find_one({"id": bid}, {"_id": 0})
    blk = DB.blocks.find_one({"id": bk["block_id"]}, {"_id": 0, "milestones": 1, "construction_stages": 1})
    portal = {r["seq"]: (r["cash_expected_paise"], r["account_expected_paise"])  # what /portal/bookings/{id}/schedule serves
              for r in schedule(bk, blk, list(DB.demands.find({"booking_id": bid}, {"_id": 0})))}  # fmt: skip
    for seq, c, a in bills():
        assert erp[seq] == portal[seq] == (c, a), (seq, erp[seq], portal[seq], c, a)
