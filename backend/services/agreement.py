"""Phase 3A REQ-531, 534…539: the Agreement gate — card / readiness, "Ask for full P5", Agreement done (with the held
catch-up), registration, and the gate on the old "Agreement signed" action."""

from datetime import date, timedelta

from db import db
from services import billing_rule as BR
from services import clock
from services.gapless import DEMAND
from services.money import inr as fmt_inr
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


def loan_warning(b: dict, mode_code: str | None) -> list[dict]:
    """3A: amber "Home loan before agreement" (a warning only, never a block) on a p5_first booking not yet agreed."""
    if mode_code != "LOAN_DISBURSEMENT" or BR.rule_of(b) != BR.P5_FIRST:
        return []
    if BR.is_agreed(b) or (b.get("agreement") or {}).get("registered_on"):
        return []
    return [
        {
            "code": "HOME_LOAN_BEFORE_AGREEMENT",
            "tone": "amber",
            "message": "Home loan before agreement — the agreement is not signed yet; the loan is recorded, check with the bank",
        }
    ]


def figures(b: dict, demands: list[dict]) -> dict:
    """Pure: the card's money facts from the booking summary (cleared receipts only) and its live bills."""
    s = b.get("summary") or {}
    P, A = b["cash_agreed_paise"], b["account_agreed_paise"]
    p_net = max(0, P - (s.get("cash_waived_paise") or 0))  # a P5 waiver reduces P left
    recv_c, recv_a = s.get("cash_paid_paise") or 0, s.get("account_paid_paise") or 0
    bc, ba = BR.billed(demands)
    p5_left = max(0, p_net - recv_c)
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
        "account_billed_above_cap": BR.overflowing(b, ba),  # 3O REQ-653 (3O retired "held until agreement")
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
        return clock.day_of(s["last_payment_at"]) if s.get("last_payment_at") else None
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
        "agreement_value_paise": BR.cap_base(b) + _gst_total(b),  # MC4: + Cash when the booking included it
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
        "demand_number": None,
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
    await DEMAND.insert(d, co, clock.today())  # BK2: the insert takes the number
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
    if (b.get("agreement") or {}).get("p5_asked_at"):
        raise ApiError(409, "P5 balance was already asked for", "ALREADY_ASKED")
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
    await write_audit(
        user, "booking.agreement_p5_asked", "booking", b["id"], after={**out, "demand_number": d["demand_number"]}
    )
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
    if BR.rule_of(b) == BR.P5_FIRST and not body.get("paper_file_ids"):  # REQ-535, also via the old action
        raise ApiError(422, "Upload the signed agreement copy to mark the agreement done", "VALIDATION_ERROR")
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
        return {"preview": True, **plan, "override": bool(override)}
    reg = body.get("registration") or None
    ag = {
        "signed_on": signed.isoformat(),
        "mode": body.get("mode") or "In person",
        "executed_at": body.get("executed_at"),
        "witnesses": [w for w in (body.get("witness1"), body.get("witness2")) if w],
        "notes": body.get("notes"),
        "paper_file_ids": body.get("paper_file_ids") or [],
        "registration_file_ids": (reg or {}).get("registration_file_ids") or [],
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
        before={"plan_acceptance": None, "p5_left_paise": c["p5_left_paise"]},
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


READY_PENDING_DAYS, SIGNED_UNREGISTERED_DAYS = 15, 30  # REQ-540 thresholds (settings: agreement_alert_days)
_B = {
    "_id": 0,
    "id": 1,
    "booking_number": 1,
    "customer_id": 1,
    "customer_name": 1,
    "project_id": 1,
    "project_name": 1,
    "block_id": 1,
    "block_name": 1,
    "flat_snapshot.flat_number": 1,
    "cash_agreed_paise": 1,
    "account_agreed_paise": 1,
    "summary": 1,
    "billing_rule": 1,
    "plan_acceptance": 1,
    "agreement": 1,
    "raised_percent": 1,
    "booking_date": 1,
    "status": 1,
    "is_family": 1,
    "other_charges.code": 1,
    "other_charges.total_paise": 1,
}


def alerts(b: dict, f: dict, days: int | None, p5_overdue: bool) -> list[dict]:
    """REQ-540 (pure): the agreement alerts for one booking."""
    out, st = [], f["status"]
    if st == "Not ready" and f["rule"] == BR.P5_FIRST and p5_overdue:
        out.append({"tone": "red", "text": f"P5 {fmt_inr(f['p5_left_paise'])} left before agreement"})
    if st == "Ready for agreement":
        if days is not None and days > READY_PENDING_DAYS:
            out.append({"tone": "amber", "text": f"Ready, agreement pending {days} days"})
        else:
            out.append({"tone": "green", "text": "Ready for agreement"})
    if f["account_above_cap"]:
        out.append({"tone": "info", "text": "Account above 10 % before agreement — allowed, noted"})
    if f["account_billed_above_cap"]:
        out.append({"tone": "red", "text": BR.OVERFLOW_ALERT, "code": "ACCOUNT_BEYOND_CAP"})
    if st.startswith("Signed") and days is not None and days > SIGNED_UNREGISTERED_DAYS:
        out.append({"tone": "amber", "text": f"Signed, not registered {days} days"})
    if (
        st in ("Signed", "Signed (override)", "Registered")
        and (b.get("agreement") or {})
        and not (b.get("agreement") or {}).get("paper_file_ids")
    ):
        out.append({"tone": "amber", "text": "Agreement paper missing"})
    return out


async def _billed_map(ids: list[str]) -> dict:
    """P5 / Account billed per p5_first booking (plan + rule bills), one aggregate."""
    if not ids:
        return {}
    match = {
        "booking_id": {"$in": ids},
        "voided": {"$ne": True},
        "$or": [{"trigger_type": {"$ne": "MANUAL"}}, {"source": {"$in": list(BR.CATCH_UP_SOURCES)}}],
    }
    grp = {"_id": "$booking_id", "c": {"$sum": "$cash_demand_paise"}, "a": {"$sum": "$account_demand_paise"}}
    return {g["_id"]: g async for g in db.demands.aggregate([{"$match": match}, {"$group": grp}])}


async def status_map(booking_ids: list[str]) -> dict:
    """REQ-542: {booking_id: agreement status} for report rows (read only; 3O retired the held figure)."""
    books = await db.bookings.find({"id": {"$in": booking_ids}}, _B).to_list(None)
    billed = await _billed_map([b["id"] for b in books if BR.rule_of(b) == BR.P5_FIRST])
    out = {}
    for b in books:
        g = billed.get(b["id"]) or {}
        f = figures(b, [{"cash_demand_paise": g.get("c") or 0, "account_demand_paise": g.get("a") or 0}])
        out[b["id"]] = f["status"]
    return out


async def desk(user: dict, project_id=None, block_id=None, status=None, family=None) -> dict:
    """REQ-541: every active booking's agreement row; one bookings read + one demands aggregate (p5_first only)."""
    from deps import project_scope_filter

    q = {"company_id": user["company_id"], "status": "Active", **project_scope_filter(user)}
    if project_id:
        q["project_id"] = project_id
    if block_id:
        q["block_id"] = block_id
    from services.family import family_ids

    fam = await family_ids(user["company_id"])
    if family is not None:
        q["customer_id"] = {"$in": list(fam)} if family else {"$nin": list(fam)}
    books = await db.bookings.find(q, _B).to_list(None)
    p5f = [b["id"] for b in books if BR.rule_of(b) == BR.P5_FIRST]
    billed = await _billed_map(p5f)
    overdue = (
        set(
            await db.demands.distinct(
                "booking_id",
                {
                    "booking_id": {"$in": p5f},
                    "voided": {"$ne": True},
                    "status": {"$in": ["Open", "Partially Paid"]},
                    "cash_demand_paise": {"$gt": 0},
                    "due_date": {"$lt": clock.today_iso()},
                },
            )
        )
        if p5f
        else set()
    )
    custs = {
        c["id"]: c.get("phone")
        for c in await db.customers.find(
            {"id": {"$in": list({b["customer_id"] for b in books})}}, {"_id": 0, "id": 1, "phone": 1}
        ).to_list(None)
    }
    today, rows, counts = clock.today(), [], {s: 0 for s in STATUSES}
    for b in books:
        g = billed.get(b["id"]) or {}
        f = figures(b, [{"cash_demand_paise": g.get("c") or 0, "account_demand_paise": g.get("a") or 0}])
        since = _since(b, f["status"])
        days = (today - date.fromisoformat(since)).days if since else None
        if f["rule"] == BR.P5_FIRST:  # the gate's counts / held / alerts are about P5-first bookings only
            counts[f["status"]] += 1
        if status and f["status"] != status:
            continue
        rows.append(
            {
                "booking_id": b["id"],
                "booking_number": b["booking_number"],
                "project_name": b.get("project_name"),
                "block_name": b.get("block_name"),
                "flat_number": (b.get("flat_snapshot") or {}).get("flat_number"),
                "customer_name": b.get("customer_name"),
                "phone": custs.get(b["customer_id"]),
                "is_family": b["customer_id"] in fam,
                **{
                    k: f[k]
                    for k in (
                        "rule",
                        "status",
                        "p5_net_paise",
                        "p5_received_paise",
                        "p5_left_paise",
                        "account_received_paise",
                        "cap_paise",
                        "account_billed_above_cap",
                        "p5_billed_paise",
                    )
                },
                "days_in_status": days,
                "can_ask_full_p5": f["rule"] == BR.P5_FIRST
                and not BR.is_agreed(b)
                and f["p5_billed_paise"] < f["p5_net_paise"],
                "alerts": alerts(b, f, days, b["id"] in overdue) if f["rule"] == BR.P5_FIRST else [],
            }
        )
    rows.sort(key=lambda r: (STATUSES.index(r["status"]), -(r["days_in_status"] or 0), r["booking_number"]))  # ORD5
    beyond = sum(1 for r in rows if r["account_billed_above_cap"])  # 3O REQ-653: the desk / Home count
    return {"items": rows, "counts": counts, "total": len(rows), "account_beyond_cap_count": beyond}


DESK_COLS = [
    ("Booking", "booking_number"),
    ("Project", "project_name"),
    ("Tower", "block_name"),
    ("Flat", "flat_number"),
    ("Customer", "customer_name"),
    ("Phone", "phone"),
    ("Status", "status"),
    ("P5", "p5_net_paise"),
    ("P5 received", "p5_received_paise"),
    ("P5 left", "p5_left_paise"),
    ("Account received", "account_received_paise"),
    ("Cap", "cap_paise"),
    ("Days in status", "days_in_status"),
]


def desk_xlsx(rows: list[dict]) -> bytes:
    import io

    from openpyxl import Workbook

    wb = Workbook()
    ws = wb.active
    ws.title = "Agreement desk"
    ws.append([h for h, _ in DESK_COLS])
    for r in rows:
        ws.append([(r[k] or 0) / 100 if k.endswith("_paise") else r[k] for _, k in DESK_COLS])
    ws.freeze_panes = "A2"
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def desk_pdf(rows: list[dict], company: dict, counts: dict) -> bytes:
    from services.pdf import BrandedDoc

    doc = BrandedDoc(
        "Agreement desk", company, landscape_mode=True, subtitle=" · ".join(f"{k} {v}" for k, v in counts.items())
    )
    money = {k for _, k in DESK_COLS if k.endswith("_paise")}
    doc.table(
        [h for h, _ in DESK_COLS if h != "Phone"],
        [
            [
                fmt_inr(r[k] or 0) if k in money else (r[k] if r[k] is not None else "—")
                for h, k in DESK_COLS
                if h != "Phone"
            ]
            for r in rows
        ],
        align_right=list(range(6, 13)),
        font_size=7,
    )
    return doc.build()
