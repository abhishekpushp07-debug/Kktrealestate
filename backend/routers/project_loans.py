"""R0-B Bank project loans (REQ-476…481): a reminder ledger — loans, disbursements, schedule, monthly "Mark done",
Home reminder from 5 days before due, and "Money from all sources". Repayments never touch customer money."""

import uuid
from datetime import date, timedelta
from typing import Literal

from fastapi import APIRouter, Depends, Request
from pydantic import Field

from db import db
from deps import ensure_project_access, require
from services import clock
from services import family as FAM
from services.loan_schedule import generate
from services.pdf import fmt_date, inr
from utils import ApiError, StrictModel, base_doc, client_ip, get_or_404, now_iso, write_audit

router = APIRouter(prefix="/project-loans", tags=["project-loans"])
REMIND_DAYS = 5


class LoanIn(StrictModel):
    bank: str = Field(min_length=2, max_length=80)
    branch: str | None = Field(default=None, max_length=80)
    account_no: str = Field(min_length=2, max_length=40)
    project_id: str | None = None  # None = All projects
    sanction_amount: float = Field(gt=0)
    sanction_date: date
    interest_pa: float = Field(ge=0, le=40)
    rate_type: Literal["fixed", "floating"] = "fixed"
    tenure_months: int = Field(ge=1, le=360)
    moratorium_months: int = Field(default=0, ge=0, le=120)
    repayment_type: Literal["EMI", "PRINCIPAL_INTEREST", "INTEREST_BULLET", "CUSTOM"] = "EMI"
    first_due_date: date | None = None
    sanction_letter_file_id: str | None = None
    notes: str | None = Field(default=None, max_length=500)


class DisbIn(StrictModel):
    date: date
    amount: float = Field(gt=0)
    block_id: str | None = None  # None = General
    reference: str | None = Field(default=None, max_length=80)
    note: str | None = Field(default=None, max_length=300)


class RowIn(StrictModel):
    due_date: date
    amount: float = Field(gt=0)
    principal: float | None = None
    interest: float | None = None


class ScheduleIn(StrictModel):
    rows: list[RowIn] | None = None  # by hand; None = generate from the terms


class DoneIn(StrictModel):
    paid_on: date
    amount: float = Field(gt=0)
    reference: str | None = Field(default=None, max_length=80)


class DueIn(StrictModel):
    due_date: date


def _p(x: float | None) -> int | None:
    return None if x is None else round(x * 100)


def _status(r: dict, today: str) -> str:
    return "Done" if r.get("done") else ("Late" if r["due_date"] < today else "Due")


async def _loan(loan_id: str, user: dict) -> dict:
    return await get_or_404(db.project_loans, loan_id, "Project loan", {"company_id": user["company_id"]})


async def _out(loan: dict) -> dict:
    today = clock.today().isoformat()
    disb = (
        await db.loan_disbursements.find({"loan_id": loan["id"]}, {"_id": 0})
        .sort([("date", 1), ("id", 1)])
        .to_list(None)
    )
    sched = (
        await db.loan_repayments.find({"loan_id": loan["id"]}, {"_id": 0})
        .sort([("due_date", 1), ("n", 1)])
        .to_list(None)
    )
    for r in sched:
        r["status"] = _status(r, today)
    total = sum(d["amount_paise"] for d in disb)
    return {
        **{k: v for k, v in loan.items() if k != "_id"},
        "disbursements": disb,
        "schedule": sched,
        "disbursed_paise": total,
        "still_to_draw_paise": loan["sanction_paise"] - total,
        "schedule_total_paise": sum(r["amount_paise"] for r in sched),
        "done_count": sum(1 for r in sched if r.get("done")),
    }


@router.get("")
async def list_loans(user: dict = Depends(require("finance.project_loan.view"))):
    loans = (
        await db.project_loans.find({"company_id": user["company_id"]}, {"_id": 0}).sort("created_at", 1).to_list(500)
    )
    return {"items": [await _out(x) for x in loans]}


@router.get("/{loan_id}")
async def get_loan(loan_id: str, user: dict = Depends(require("finance.project_loan.view"))):
    return await _out(await _loan(loan_id, user))


@router.post("", status_code=201)
async def create_loan(body: LoanIn, request: Request, user: dict = Depends(require("finance.project_loan.create"))):
    d = body.model_dump()
    doc = {
        **base_doc(user, user["company_id"]),
        **{k: v for k, v in d.items() if k not in ("sanction_amount", "sanction_date", "first_due_date")},
        "sanction_paise": _p(body.sanction_amount),
        "sanction_date": body.sanction_date.isoformat(),
        "first_due_date": (body.first_due_date or (body.sanction_date + timedelta(days=30))).isoformat(),
    }
    await db.project_loans.insert_one(dict(doc))
    if body.repayment_type != "CUSTOM":
        await _write_schedule(doc, None)
    await write_audit(
        user,
        "project_loan.create",
        "project_loan",
        doc["id"],
        after={"bank": body.bank, "sanction_paise": doc["sanction_paise"]},
        ip=client_ip(request),
    )
    return await _out(doc)


async def _write_schedule(loan: dict, rows: list[RowIn] | None):
    if rows is None:
        gen = generate(
            loan["sanction_paise"] // 100, loan["interest_pa"], loan["tenure_months"], loan["moratorium_months"],
            loan["repayment_type"], date.fromisoformat(loan["first_due_date"]),
        )  # fmt: skip
    else:
        gen = [
            {
                "n": i + 1,
                "due_date": r.due_date.isoformat(),
                "kind": "By hand",
                "amount_paise": _p(r.amount),
                "principal_paise": _p(r.principal),
                "interest_paise": _p(r.interest),
            }  # fmt: skip
            for i, r in enumerate(sorted(rows, key=lambda r: r.due_date))
        ]
    # LOAN1: a reader never sees the schedule empty: one unit of work (a transaction where the database has them), and an
    # order safe without one: each pending row is rewritten in place / added first (a fresh id, as before), then the
    # pending rows no longer in the schedule go.
    from uow import unit_of_work

    async with unit_of_work():
        done = {
            r["n"] for r in await db.loan_repayments.find({"loan_id": loan["id"], "done": True}, {"n": 1}).to_list(None)
        }
        want = [g for g in gen if g["n"] not in done]
        for g in want:
            await db.loan_repayments.update_one(
                {"loan_id": loan["id"], "n": g["n"], "done": {"$ne": True}},
                {"$set": {**g, "id": str(uuid.uuid4()), "company_id": loan["company_id"], "done": False},
                 "$setOnInsert": {"loan_id": loan["id"]}},
                upsert=True,
            )  # fmt: skip
        await db.loan_repayments.delete_many(
            {"loan_id": loan["id"], "done": {"$ne": True}, "n": {"$nin": [g["n"] for g in want]}}
        )


@router.put("/{loan_id}/schedule")
async def put_schedule(
    loan_id: str, body: ScheduleIn, request: Request, user: dict = Depends(require("finance.project_loan.edit"))
):
    loan = await _loan(loan_id, user)
    if loan.get("project_id"):  # WPF2a: a project's loan → 404 outside the scope; a company-wide loan has no project
        ensure_project_access(user, loan["project_id"])
    await _write_schedule(loan, body.rows)
    await write_audit(
        user,
        "project_loan.schedule",
        "project_loan",
        loan_id,
        after={"rows": len(body.rows) if body.rows else "generated"},
        ip=client_ip(request),
    )
    return await _out(loan)


@router.post("/{loan_id}/disbursements", status_code=201)
async def add_disbursement(
    loan_id: str, body: DisbIn, request: Request, user: dict = Depends(require("finance.project_loan.edit"))
):
    loan = await _loan(loan_id, user)
    if loan.get("project_id"):  # WPF2a: a project's loan → 404 outside the scope; a company-wide loan has no project
        ensure_project_access(user, loan["project_id"])
    before = sum(
        d["amount_paise"]
        for d in await db.loan_disbursements.find({"loan_id": loan_id}, {"amount_paise": 1}).to_list(None)
    )
    block = await db.blocks.find_one({"id": body.block_id}, {"_id": 0, "name": 1, "code": 1}) if body.block_id else None
    doc = {
        "id": str(uuid.uuid4()), "loan_id": loan_id, "company_id": loan["company_id"], "date": body.date.isoformat(),
        "amount_paise": _p(body.amount), "block_id": body.block_id, "block_name": (block or {}).get("name") or "General",  # noqa: E501
        "reference": body.reference, "note": body.note, "created_at": now_iso(), "created_by": user["id"],
    }  # fmt: skip
    await db.loan_disbursements.insert_one(dict(doc))
    await write_audit(
        user,
        "project_loan.disburse",
        "project_loan",
        loan_id,
        after={"amount_paise": doc["amount_paise"], "block": doc["block_name"]},
        ip=client_ip(request),
    )
    over = before + doc["amount_paise"] - loan["sanction_paise"]
    return {**doc, "warning": f"Disbursed now exceeds the sanction by ₹{over / 100:,.0f}" if over > 0 else None}


@router.post("/{loan_id}/repayments/{row_id}/done")
async def mark_done(
    loan_id: str,
    row_id: str,
    body: DoneIn,
    request: Request,
    user: dict = Depends(require("finance.project_loan.edit")),
):
    loan = await _loan(loan_id, user)
    if loan.get("project_id"):  # WPF2a: a project's loan → 404 outside the scope; a company-wide loan has no project
        ensure_project_access(user, loan["project_id"])
    r = await db.loan_repayments.find_one_and_update(
        {"id": row_id, "loan_id": loan_id, "done": {"$ne": True}},
        {
            "$set": {
                "done": True,
                "paid_on": body.paid_on.isoformat(),
                "paid_paise": _p(body.amount),
                "reference": body.reference,
                "done_by": user["id"],
                "done_at": now_iso(),
            }
        },
    )
    if not r:
        raise ApiError(409, "Already marked done or not found", "ALREADY_DONE")
    await write_audit(
        user,
        "project_loan.repayment_done",
        "project_loan",
        loan_id,
        after={"row": r["n"], "paid_paise": _p(body.amount)},
        ip=client_ip(request),
    )
    return {"ok": True}


@router.patch("/{loan_id}/repayments/{row_id}")
async def move_due(
    loan_id: str, row_id: str, body: DueIn, request: Request, user: dict = Depends(require("finance.project_loan.edit"))
):
    loan = await _loan(loan_id, user)
    if loan.get("project_id"):  # WPF2a: a project's loan → 404 outside the scope; a company-wide loan has no project
        ensure_project_access(user, loan["project_id"])
    r = await db.loan_repayments.find_one_and_update(
        {"id": row_id, "loan_id": loan_id, "done": {"$ne": True}}, {"$set": {"due_date": body.due_date.isoformat()}}
    )
    if not r:
        raise ApiError(409, "Done rows can't be moved", "ALREADY_DONE")
    await write_audit(
        user,
        "project_loan.repayment_moved",
        "project_loan",
        loan_id,
        before={"due_date": r["due_date"]},
        after={"due_date": body.due_date.isoformat()},
        ip=client_ip(request),
    )
    return {"ok": True}


async def reminders(company_id: str) -> list[dict]:
    """REQ-479: every not-done repayment due within 5 days (or already late)."""
    today = clock.today()
    upto = (today + timedelta(days=REMIND_DAYS)).isoformat()
    loans = {
        x["id"]: x
        async for x in db.project_loans.find(
            {"company_id": company_id}, {"_id": 0, "id": 1, "bank": 1, "account_no": 1}
        )
    }
    out = []
    async for r in db.loan_repayments.find(
        {"company_id": company_id, "done": {"$ne": True}, "due_date": {"$lte": upto}}, {"_id": 0}
    ).sort("due_date", 1):
        late = r["due_date"] < today.isoformat()
        out.append(
            {
                "loan_id": r["loan_id"],
                "row_id": r["id"],
                "due_date": r["due_date"],
                "amount_paise": r["amount_paise"],
                "late": late,
                "bank": loans.get(r["loan_id"], {}).get("bank"),
                "text": f"Project loan: {inr(r['amount_paise'])} due on {fmt_date(r['due_date'])} — not marked done",
            }  # fmt: skip
        )
    return out


@router.get("/reminders/home")
async def home_reminders(user: dict = Depends(require("finance.project_loan.view"))):
    return {"items": await reminders(user["company_id"])}


async def notify_due(company_id: str) -> int:
    """Daily: one notification per due-soon / late row per day to owner / admin roles."""
    from services.notify import notify_roles

    n, day = 0, clock.today().isoformat()
    for r in await reminders(company_id):
        key = f"{r['row_id']}:{day}"
        if await db.loan_notices.find_one({"key": key}):
            continue
        await db.loan_notices.insert_one({"key": key, "company_id": company_id})
        await notify_roles(
            company_id,
            ["Super Admin", "Admin"],
            "Project loan repayment",
            r["text"] + (" (late)" if r["late"] else ""),
            "project_loan",
            "project_loan",
            r["loan_id"],
            "/project-loans",
        )
        n += 1
    return n


@router.post("/reminders/notify")
async def notify_now(request: Request, user: dict = Depends(require("finance.project_loan.edit"))):
    sent = await notify_due(user["company_id"])
    await write_audit(
        user, "project_loan.notify", "project_loan", "reminders", after={"sent": sent}, ip=client_ip(request)
    )
    return {"sent": sent}


@router.get("/money/all-sources")
async def money_all_sources(user: dict = Depends(require("finance.project_loan.view"))):
    """REQ-480: customer receipts (P5 mode / Account / home-loan) + family receipts + project-loan disbursements."""
    cid = user["company_id"]
    fam = await FAM.family_ids(cid)
    parts = {"p5_paise": 0, "account_paise": 0, "home_loan_paise": 0, "family_paise": 0}
    async for p in db.payments.find(
        {"company_id": cid, "status": "Cleared"},
        {"_id": 0, "amount_paise": 1, "payment_mode_code": 1, "customer_id": 1},
    ):
        if p.get("customer_id") in fam:
            parts["family_paise"] += p["amount_paise"]
        elif p.get("payment_mode_code") == "CASH":
            parts["p5_paise"] += p["amount_paise"]
        elif p.get("payment_mode_code") == "LOAN_DISBURSEMENT":
            parts["home_loan_paise"] += p["amount_paise"]
        else:
            parts["account_paise"] += p["amount_paise"]
    disb = await db.loan_disbursements.aggregate(
        [{"$match": {"company_id": cid}}, {"$group": {"_id": None, "s": {"$sum": "$amount_paise"}}}]
    ).to_list(1)
    parts["project_loan_paise"] = disb[0]["s"] if disb else 0
    return {**parts, "total_paise": sum(parts.values())}
