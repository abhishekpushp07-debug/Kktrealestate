"""Phase 3O (REQ-651…657, JRN-359…362): Account overflow before the agreement — nothing is held; overflow Account
bills carry the remark; the alert; no catch-up when nothing is outstanding; plan change / transfer keep the rule."""

import uuid
from datetime import date

import pytest

from services import billing_rule as BR
from tests.test_agreement_3a import DB, _get, _p5_first_booking, _paper, _plan_bills, _post
from tests.test_phase3j_api import _costed
from tests.test_phase3j_iter21 import _modes, _pay

A, P = 40_00_000_00, 60_00_000_00  # ₹1 Cr = P5 60 L + Account 40 L (the owner's worked table)
L = 1_00_000_00


@pytest.mark.parametrize(
    "s, p5, acc", [(10, 6, 4), (50, 46, 4), (64, 60, 4), (70, 60, 10), (80, 60, 20), (100, 60, 40)]
)
def test_worked_table(s, p5, acc):
    bc = ba = 0
    for x in sorted({10, s}):
        dc, da, held = BR.step(A, P, x, False, bc, ba)
        bc, ba = bc + dc, ba + da
        assert held == 0
    assert (bc, ba) == (p5 * L, acc * L)


def test_70_bills_6_lakh_account_with_remark():
    dc, da, _ = BR.step(A, P, 70, False, 60 * L, 4 * L)  # after 64 %
    b = {"billing_rule": "p5_first", "account_agreed_paise": A}
    assert (dc, da) == (0, 6 * L) and BR.remark(b, 4 * L, da) == BR.REMARK
    gst = A // 100  # GST at 1 % of Account follows the Account billed: the ₹6 L bill carries ₹6,000
    assert BR.gst_target(gst, 10 * L, A) - BR.gst_target(gst, 4 * L, A) == 6_000_00
    assert BR.remark(b, 0, 4 * L) is None  # up to the cap: no remark
    assert BR.remark({**b, "agreement": {"status": "Signed"}}, 4 * L, da) is None
    assert BR.remark({**b, "billing_rule": "proportional"}, 4 * L, da) is None


def test_agreed_and_proportional_unchanged():
    assert BR.step(A, P, 70, True, 0, 0) == (60 * L, 10 * L, 0)
    assert BR.step(A, P, 50, True, 0, 0) == (50 * L, 0, 0)


def _overflowed(h):
    b = _p5_first_booking(h, share=0.6)  # P5 fully billed by 70 %, the 90 % stage overflows to Account
    bills = _plan_bills(b["id"])
    ba = sum(d["account_demand_paise"] for d in bills)
    assert ba > BR.cap(b["account_agreed_paise"]) and any(d.get("agreement_remark") == BR.REMARK for d in bills)
    return b


def test_partial_payment_keeps_targets_and_ties(admin_headers):
    h = admin_headers
    b = _overflowed(h)
    before = [(d["cash_demand_paise"], d["account_demand_paise"]) for d in _plan_bills(b["id"])]
    r = _pay(h, b, _modes(h)["CASH"], 25000, allocation="auto")
    assert r.status_code in (200, 201), r.text
    assert [(d["cash_demand_paise"], d["account_demand_paise"]) for d in _plan_bills(b["id"])] == before
    s = DB.bookings.find_one({"id": b["id"]}, {"summary": 1})["summary"]
    assert s["total_udhar_paise"] - s["total_jama_paise"] == s["outstanding_paise"] - s["advance_paise"]
    assert _get(h, f"/bookings/{b['id']}/agreement")["account_billed_above_cap"]


def test_plan_change_before_agreement_follows_overflow(admin_headers):
    h = admin_headers
    b = _p5_first_booking(h, share=0.6)
    code = f"P3O{uuid.uuid4().hex[:5].upper()}"
    ins = [{"seq": 1, "name": "On booking", "percent": 80, "trigger_type": "ON_BOOKING"}] + [
        {"seq": 2, "name": "Later", "percent": 20, "trigger_type": "ON_DATE", "trigger_date": "2099-01-01"}
    ]
    plan = _post(h, "/master/payment-plans", {"name": f"3O {code}", "code": code, "installments": ins}).json()
    a = {"payment_plan_id": plan["id"], "project_id": b["project_id"], "block_id": b["block_id"]}
    assert _post(h, "/payment-plan-assignments", a).status_code in (200, 201)
    r = _post(h, f"/bookings/{b['id']}/payment-plan", {"payment_plan_id": plan["id"], "reason": "3O plan change"})
    assert r.status_code == 200, r.text
    card = _get(h, f"/bookings/{b['id']}/agreement")
    D = b["account_agreed_paise"] + b["cash_agreed_paise"]
    assert card["p5_billed_paise"] + card["account_billed_paise"] == BR.pct_of(D, 80)  # REQ-657
    assert card["account_billed_paise"] > BR.cap(b["account_agreed_paise"]) and card["account_billed_above_cap"]


def test_transfer_before_agreement_keeps_ties(admin_headers):
    h = admin_headers
    b = _overflowed(h)
    f2, _ = _costed(h)
    r = _post(
        h, f"/bookings/{b['id']}/transfer",
        {"new_flat_id": f2["id"], "reason": "3O transfer test", "price_handling": "keep_agreement"},
    )  # fmt: skip
    assert r.status_code in (200, 201), r.text
    card = _get(h, f"/bookings/{b['id']}/agreement")
    D = b["account_agreed_paise"] + b["cash_agreed_paise"]
    assert card["p5_billed_paise"] + card["account_billed_paise"] == BR.pct_of(D, 90)


def test_agreement_after_overflow_no_catch_up_and_letter_remark(admin_headers):
    h = admin_headers
    b = _overflowed(h)
    d = next(x for x in _plan_bills(b["id"]) if x.get("agreement_remark"))
    import requests

    from tests.test_agreement_3a import API

    pdf = requests.get(f"{API}/bookings/{b['id']}/demands/{d['id']}/letter.pdf", headers=h, timeout=60)
    assert pdf.status_code == 200 and pdf.content[:4] == b"%PDF", pdf.status_code
    import io

    import pypdfium2 as pdfium

    doc = pdfium.PdfDocument(io.BytesIO(pdf.content))
    text = (
        " ".join(doc[i].get_textpage().get_text_range() for i in range(len(doc))).replace("\r", "").replace("\n", " ")
    )
    assert BR.REMARK in text and "₹" in text
    body = {"signed_on": date.today().isoformat(), "paper_file_ids": [_paper(b)], "override_reason": "3O test"}
    prev = _post(h, f"/bookings/{b['id']}/agreement", {**body, "preview": True}).json()
    assert prev["catch_up_account_paise"] == 0 and prev["catch_up_cash_paise"] == 0
    r = _post(h, f"/bookings/{b['id']}/agreement", body)
    assert r.status_code == 200 and r.json()["bills"] == [], r.text
    assert not _get(h, f"/bookings/{b['id']}/agreement")["account_billed_above_cap"]


def test_portal_schedule_carries_the_remark(admin_headers):
    """REQ-652: the customer's portal schedule shows the remark on the overflow stage (in-process, as the portal calls it)."""
    import asyncio
    import os

    from motor.motor_asyncio import AsyncIOMotorClient

    import routers.portal as portal
    from tests.test_agreement_3a import DB

    b = _overflowed(admin_headers)
    doc = DB.bookings.find_one({"id": b["id"]}, {"_id": 0})

    async def run():  # a Motor client bound to this loop (the module one may belong to another test's loop)
        saved, portal.db = portal.db, AsyncIOMotorClient(os.environ["MONGO_URL"])[DB.name]
        try:
            return await portal.booking_schedule(doc)
        finally:
            portal.db = saved

    items = asyncio.run(run())["items"]
    assert BR.REMARK in [i["remark"] for i in items], items


# ---- root's money proof: ₹1 Cr / P5 ₹60 L / Account ₹40 L through the real raise path, preview and print --------------
WORKED = [(10, 6, 4), (50, 46, 4), (64, 60, 4), (70, 60, 10), (80, 60, 20), (100, 60, 40)]  # s, P5 L, Account L


def test_money_proof_raise_preview_and_print_use_the_one_rule():
    from services import dues_engine as DE

    b = {"id": "proof", "billing_rule": "p5_first", "account_agreed_paise": A, "cash_agreed_paise": P}
    billed, cum, rows = [0, 0], 0.0, []
    for s, p5, acc in WORKED:  # stage raises: dues_engine.rule_raise, exactly as raise_demands / demand preview call it
        before_a = billed[1]
        dc, da, cum = DE.rule_raise(b, cum, s - cum, billed)
        assert cum == s and (billed[0], billed[1]) == (p5 * L, acc * L), (s, billed)
        assert billed[0] + billed[1] == BR.pct_of(A + P, s)  # REQ-657: P5 + Account billed = s × D
        rows.append((dc, da, BR.remark(b, before_a, da)))
    assert [r[2] for r in rows] == [None, None, None, BR.REMARK, BR.REMARK, BR.REMARK]  # remark only above Cap
    assert [(r[0], r[1]) for r in rows] == BR.projection(b, [s for s, _, _ in WORKED])  # schedule preview / print
    gst = A // 100
    assert BR.gst_target(gst, 40 * L, A) == gst  # GST follows Account billed: all of it at 100 %
    agreed = {**b, "agreement": {"status": "Signed"}}
    assert BR.step(A, P, 100, True, 60 * L, 40 * L) == (0, 0, 0)  # agreement afterwards: nothing outstanding → no bill
    assert BR.remark(agreed, 40 * L, 1) is None and not BR.overflowing(agreed, 40 * L)


def test_req656_held_booking_is_billed_at_its_next_stage_raise_only():
    """Live booking held under the old rule (70 % reached, Account stuck at Cap, a marker row): nothing is back-billed
    and nothing runs at startup; the NEXT stage raise (80 %) bills the held ₹6 L plus that stage's ₹10 L, with remark."""
    from services import dues_engine as DE

    b = {"id": "held", "billing_rule": "p5_first", "account_agreed_paise": A, "cash_agreed_paise": P}
    billed = [60 * L, 4 * L]  # what the old rule billed by 70 % (held ₹6 L, never stored)
    dc, da, cum = DE.rule_raise(b, 70.0, 10, billed)
    assert (cum, dc, da) == (80.0, 0, 16 * L) and BR.remark(b, 4 * L, da) == BR.REMARK
    assert billed == [60 * L, 20 * L]


def _rows_of(o, bid):
    if isinstance(o, dict):
        if o.get("booking_id") == bid or o.get("booking_number") == bid:
            yield o
        for v in o.values():
            yield from _rows_of(v, bid)
    elif isinstance(o, list):
        for v in o:
            yield from _rows_of(v, bid)


def test_payment_dues_register_and_upcoming_carry_the_remark(admin_headers):
    """iteration_43: Payment dues → Bills raised (/demands/register) rows carry the stored remark; Upcoming dues too."""
    h = admin_headers
    b = _overflowed(h)
    full = _get(h, f"/bookings/{b['id']}")
    reg = _get(h, f"/demands/register?project_id={full['project_id']}&per_group=500")
    rows = [r for r in _rows_of(reg, b["id"]) if "demand_number" in r]
    stored = {d["demand_number"]: d.get("agreement_remark") for d in _plan_bills(b["id"])}
    assert rows and {r["demand_number"]: r.get("agreement_remark") for r in rows} == stored
    assert BR.REMARK in stored.values()
    up = _get(h, f"/reports/upcoming-dues?project_id={full['project_id']}&days=36500")
    assert all("remark" in r for r in up["items"])
