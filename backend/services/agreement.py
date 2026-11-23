"""Phase 3A REQ-531, 534…539: the Agreement gate — card / readiness, "Ask for full P5", Agreement done (with the held
catch-up), registration, and the gate on the old "Agreement signed" action."""

from datetime import date, timedelta

from db import db
from services import billing_rule as BR
from services import clock
from services.money import inr as fmt_inr
from services.numbering import generate_number
from utils import ApiError, base_doc, now_iso, write_audit

CATCH_UP_DUE_DAYS = 7
STATUSES = ("Not ready", "Ready for agreement", "Signed", "Registered", "Signed (override)")
_DEM = {
    "_id": 0,
    "cash_demand_paise": 1,
    "account_demand_paise": 1,
    "trigger_type": 1,
    "source": 1,
    "installment_seq": 1,
}


def status_of(b: dict, p5_left: int) -> str:
    ag = b.get("agreement") or {}
    if ag.get("registered_on"):
        return "Registered"
    if BR.is_agreed(b):
        return "Signed (override)" if ag.get("override") else "Signed"
    return "Ready for agreement" if p5_left <= 0 else "Not ready"


def figures(b: dict, demands: list[dict]) -> dict:
    """Pure: the card's money facts from the booking summary (cleared receipts only) and its live bills."""
    s = b.get("summary") or {}
    P, A = b["cash_agreed_paise"], b["account_agreed_paise"]
    p_net = max(0, P - (s.get("cash_waived_paise") or 0))  # a P5 waiver reduces P left
    recv_c, recv_a = s.get("cash_paid_paise") or 0, s.get("account_paid_paise") or 0
    bc, ba = BR.billed(demands)
    p5_left = max(0, p_net - recv_c)
    held = BR.held(b, b.get("raised_percent") or 0, bc, ba)
    return {
        "rule": BR.rule_of(b),
        "p5_total_paise": P,
        "p5_net_paise": p_net,
        "p5_received_paise": recv_c,
        "p5_left_paise": p5_left,
        "p5_billed_paise": bc,
        "account_total_paise": A,
        "account_received_paise": recv_a,
        "account_billed_paise": ba,
        "cap_paise": BR.cap(A),
        "account_above_cap": BR.rule_of(b) == BR.P5_FIRST and not BR.is_agreed(b) and recv_a > BR.cap(A),
        "held_paise": held,
        "pending_cheques_paise": s.get("pending_cheques_paise") or 0,
        "status": status_of(b, p5_left),
    }


def _since(b: dict, status: str) -> str | None:
    ag, s = b.get("agreement") or {}, b.get("summary") or {}
    if status == "Registered":
        return ag.get("registered_on")
    if status.startswith("Signed"):
        return ag.get("signed_on") or (b.get("plan_acceptance") or {}).get("accepted_on")
    if status == "Ready for agreement":
        return (s.get("last_payment_at") or "")[:10] or None
    return clock.day_of(b["booking_date"]) if b.get("booking_date") else None


async def card(b: dict) -> dict:
    demands = await db.demands.find({"booking_id": b["id"], "voided": {"$ne": True}}, _DEM).to_list(None)
    f = figures(b, demands)
    since = _since(b, f["status"])
    cust = await db.customers.find_one({"id": b["customer_id"]}, {"_id": 0, "pan": 1, "pan_last4": 1}) or {}
    ag = b.get("agreement") or {}
    return {
        **f,
        "since": since,
        "days_in_status": (clock.today() - date.fromisoformat(since)).days if since else None,
        "kyc_pan_on_file": bool(cust.get("pan") or cust.get("pan_last4")),
        "has_plan": bool((b.get("payment_plan_snapshot") or {}).get("installments")),
        "agreement": ag,
        "agreement_value_paise": b["account_agreed_paise"] + _gst_total(b),
        "paper_missing": f["status"] in ("Signed", "Registered", "Signed (override)") and not ag.get("paper_file_ids"),
        "can_ask_full_p5": f["rule"] == BR.P5_FIRST
        and not BR.is_agreed(b)
        and f["p5_billed_paise"] < f["p5_net_paise"],
    }


def _gst_total(b: dict) -> int:
    from services.breakdown import AGR_GST_CODE

    return sum(l.get("total_paise") or 0 for l in b.get("other_charges") or [] if l.get("code") == AGR_GST_CODE)


async def _insert_bill(b, user, name, source, cash, acct, due, note=None) -> dict:
    """A rule bill raised by amount (same shape as a manual demand), counted by the billing rule via `source`."""
    co = await db.companies.find_one({"id": b["company_id"]}, {"_id": 0})
    prev = await db.demands.find(
        {"booking_id": b["id"], "voided": {"$ne": True}}, {"_id": 0, "installment_seq": 1}
    ).to_list(None)
    seq = max([d.get("installment_seq") or 0 for d in prev] or [0]) + 100
    today = clock.today_iso()
    d = {
        **base_doc(user, b["company_id"]),
        "booking_id": b["id"],
        "customer_id": b["customer_id"],
        "customer_name": b.get("customer_name"),
        "booking_number": b["booking_number"],
        "project_id": b["project_id"],
        "block_id": b.get("block_id"),
        "flat_id": b.get("flat_id"),
        "flat_number": (b.get("flat_snapshot") or {}).get("flat_number"),
        "project_name": b.get("project_name"),
        "block_name": b.get("block_name"),
        "demand_number": await generate_number("demand", co, clock.today()),
        "installment_seq": seq,
        "milestone_seq": seq,
        "installment_name": name,
        "milestone_name": name,
        "trigger": name,
        "trigger_type": "MANUAL",
        "percent": None,
        "cumulative_percent": b.get("raised_percent") or 0,
        "source": source,
        "note": note,
        "cash_demand_paise": cash,
        "account_demand_paise": acct,
        "total_demand_paise": cash + acct,
        "demand_date": today,
        "due_date": due,
        "status": "Open",
        "paid_paise": 0,
        "voided": False,
        "posted_at": now_iso(),
    }
    await db.demands.insert_one(d)
    d.pop("_id", None)
    return d


async def _finish(b: dict, created: list[dict], user: dict) -> None:
    """Rule bills reuse the raise pipeline: GST line (follows Account billed), ledger rebuild, bill letters, audits."""
    from services.dues_engine import finish_raise

    block = await db.blocks.find_one({"id": b.get("block_id")}, {"_id": 0}) or {}
    await finish_raise(b, created, b.get("raised_percent") or 0, block, False, now_iso(), user)


async def ask_full_p5(b: dict, user: dict, due: date, preview: bool) -> dict:
    """REQ-531: one P5 bill for the unbilled P5 (P − P5 billed). No Account bill."""
    if BR.rule_of(b) != BR.P5_FIRST:
        raise ApiError(409, "This booking bills by the old proportional rule", "RULE_PROPORTIONAL")
    if BR.is_agreed(b):
        raise ApiError(409, "The agreement is already done", "ALREADY_SIGNED")
    c = await card(b)
    amount = c["p5_net_paise"] - c["p5_billed_paise"]
    if amount <= 0:
        raise ApiError(409, "All of P5 is already billed", "NOTHING_TO_RAISE")
    if due < clock.today():
        raise ApiError(422, "The due date cannot be in the past", "VALIDATION_ERROR")
    out = {"cash_paise": amount, "account_paise": 0, "due_date": due.isoformat(), "name": "P5 balance before agreement"}
    if preview:
        return {"preview": True, **out}
    claim = await db.bookings.update_one(
        {"id": b["id"], "agreement.p5_asked_at": {"$exists": False}},
        {"$set": {"agreement.p5_asked_at": now_iso(), "agreement.p5_asked_by": user["id"]}},
    )
    if not claim.modified_count:
        raise ApiError(409, "P5 balance was already asked for", "ALREADY_ASKED")
    d = await _insert_bill(b, user, out["name"], "p5_balance", amount, 0, out["due_date"])
    await _finish(b, [d], user)
    return {**out, "demand_number": d["demand_number"], "demand_id": d["id"]}


def catch_up(b: dict, f: dict) -> tuple[int, int, int]:
    """REQ-537 amounts: (P5 bill from the P5 advance, catch-up P5 part, catch-up Account part)."""
    P, A, bc, ba = f["p5_net_paise"], b["account_agreed_paise"], f["p5_billed_paise"], f["account_billed_paise"]
    if BR.rule_of(b) != BR.P5_FIRST:
        return 0, 0, 0
    p5_bill = max(0, P - bc) if f["p5_received_paise"] >= P else 0
    dc, da, _ = BR.step(A, P, b.get("raised_percent") or 0, True, bc + p5_bill, ba)
    return p5_bill, dc, da


def can_override(user: dict) -> bool:
    """REQ-536: only the Owner / Super Admin may override the P5 gate (a role, not a grantable permission)."""
    return "Super Admin" in (user.get("role_names") or [user.get("role_name")]) or bool(user.get("is_owner"))


async def save(b: dict, user: dict, body: dict, preview: bool) -> dict:
    """REQ-535…538: Agreement done. Blocked while P5 is left (p5_first) unless the owner overrides with a reason."""
    if b["status"] != "Active":
        raise ApiError(409, f"Booking is {b['status']}", "BOOKING_NOT_ACTIVE")
    if BR.is_agreed(b):
        raise ApiError(409, "The agreement is already done — add the registration instead", "ALREADY_SIGNED")
    signed = date.fromisoformat(body["signed_on"])
    if signed > clock.today() or (
        b.get("booking_date") and signed < date.fromisoformat(clock.day_of(b["booking_date"]))
    ):
        raise ApiError(422, "Signed on must be between the booking date and today", "VALIDATION_ERROR")
    _check_registration(body.get("registration"), signed)
    c = await card(b)
    override = None
    if BR.rule_of(b) == BR.P5_FIRST and c["p5_left_paise"] > 0:
        reason = (body.get("override_reason") or "").strip()
        if not (reason and can_override(user)):
            raise ApiError(
                403 if reason else 409,
                f"P5 {fmt_inr(c['p5_left_paise'])} is still to be received — the agreement can be done only after the "
                "full P5 is cleared",
                "P5_LEFT",
            )
        override = {"reason": reason, "by": user["id"], "at": now_iso(), "p5_left_paise": c["p5_left_paise"]}
    p5_bill, dc, da = catch_up(b, c)
    due = (signed + timedelta(days=CATCH_UP_DUE_DAYS)).isoformat()
    plan = {"p5_bill_paise": p5_bill, "catch_up_cash_paise": dc, "catch_up_account_paise": da, "due_date": due}
    if preview:
        return {"preview": True, **plan, "override": bool(override), "held_paise": c["held_paise"]}
    reg = body.get("registration") or None
    ag = {
        "signed_on": signed.isoformat(),
        "mode": body.get("mode") or "In person",
        "executed_at": body.get("executed_at"),
        "witnesses": [w for w in (body.get("witness1"), body.get("witness2")) if w],
        "notes": body.get("notes"),
        "paper_file_ids": body.get("paper_file_ids") or [],
        "registration_file_ids": body.get("registration_file_ids") or [],
        "status": "Registered" if reg and reg.get("registered_on") else "Signed",
        "override": override,
        "saved_by": user["id"],
        "saved_at": now_iso(),
        **({k: v for k, v in reg.items()} if reg else {}),
        "p5_asked_at": (b.get("agreement") or {}).get("p5_asked_at"),
    }
    acc = {
        "accepted_on": signed.isoformat(),
        "accepted_by_user_id": user["id"],
        "mode": ag["mode"],
        "marked_at": now_iso(),
    }
    claim = await db.bookings.update_one(  # idempotent: only the first save marks it signed and raises the catch-up
        {"id": b["id"], "plan_acceptance.marked_at": {"$exists": False}},
        {"$set": {"agreement": ag, "plan_acceptance": acc, "updated_at": now_iso()}},
    )
    if not claim.modified_count:
        raise ApiError(409, "The agreement is already done", "ALREADY_SIGNED")
    b = {**b, "agreement": ag, "plan_acceptance": acc}
    created = []
    if p5_bill:
        created.append(await _insert_bill(b, user, "P5 balance at agreement", "p5_balance", p5_bill, 0, due))
    if dc or da:
        created.append(await _insert_bill(b, user, "Catch-up at agreement", "agreement_catch_up", dc, da, due))
    if created:
        await db.bookings.update_one(
            {"id": b["id"]}, {"$set": {"agreement.catch_up_demand_ids": [d["id"] for d in created]}}
        )
        await _finish(b, created, user)
    await write_audit(
        user,
        "booking.agreement_overridden" if override else "booking.agreement_done",
        "booking",
        b["id"],
        before={"plan_acceptance": None, "p5_left_paise": c["p5_left_paise"], "held_paise": c["held_paise"]},
        after={
            "agreement": ag,
            "booking_number": b["booking_number"],
            **plan,
            "bills": [d["demand_number"] for d in created],
        },
    )
    return {
        "ok": True,
        "status": status_of(b, 0 if not override else c["p5_left_paise"]),
        **plan,
        "bills": [d["demand_number"] for d in created],
    }


def _check_registration(reg: dict | None, signed: date) -> None:
    if reg and reg.get("registered_on"):
        r = date.fromisoformat(reg["registered_on"])
        if r < signed or r > clock.today():
            raise ApiError(422, "Registered on must be between the signing date and today", "VALIDATION_ERROR")


async def register(b: dict, user: dict, reg: dict) -> dict:
    ag = b.get("agreement") or {}
    if not BR.is_agreed(b):
        raise ApiError(409, "The agreement is not done yet", "NOT_SIGNED")
    signed = date.fromisoformat(ag.get("signed_on") or (b.get("plan_acceptance") or {})["accepted_on"])
    _check_registration(reg, signed)
    new = {**ag, **reg, "status": "Registered", "registered_saved_by": user["id"], "registered_saved_at": now_iso()}
    await db.bookings.update_one({"id": b["id"]}, {"$set": {"agreement": new, "updated_at": now_iso()}})
    await write_audit(
        user, "booking.agreement_registered", "booking", b["id"], before={"agreement": ag}, after={"agreement": new}
    )
    return {"ok": True, "status": "Registered", "agreement": new}
