"""Phase 3A: Agreement card, "Ask for full P5", Agreement done (+ catch-up), registration."""

from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, Request
from pydantic import Field

from db import db
from deps import ensure_project_access, require_any
from services import agreement as AG
from utils import StrictModel, get_or_404

router = APIRouter(prefix="/bookings", tags=["agreement"])
MARK = ("sales.agreement.mark", "sales.booking.create")  # REQ-539: Sales / Accounts / Admin


async def _load(booking_id: str, user: dict) -> dict:
    b = await get_or_404(db.bookings, booking_id, "Booking", {"company_id": user["company_id"]})
    ensure_project_access(user, b["project_id"])
    return b


@router.get("/{booking_id}/agreement")
async def agreement_card(booking_id: str, user: dict = Depends(require_any("sales.agreement.view", *MARK))):
    b = await _load(booking_id, user)
    return {**await AG.card(b), "can_override": AG.can_override(user)}


class AskP5In(StrictModel):
    due_date: date
    preview: bool = False


@router.post("/{booking_id}/agreement/ask-p5")
async def ask_full_p5(booking_id: str, body: AskP5In, request: Request, user: dict = Depends(require_any(*MARK))):
    return await AG.ask_full_p5(await _load(booking_id, user), user, body.due_date, body.preview)


class RegistrationIn(StrictModel):
    registered_on: str
    registration_no: str | None = Field(default=None, max_length=80)
    sub_registrar: str | None = Field(default=None, max_length=120)
    stamp_duty: float | None = Field(default=None, ge=0)  # ₹ (facts, not bills); stored in paise
    registration_fee: float | None = Field(default=None, ge=0)
    paid_by: Literal["Customer", "Builder", "Shared"] | None = None
    registration_file_ids: list[str] = []


class AgreementIn(StrictModel):
    signed_on: str
    mode: Literal["In person", "WhatsApp", "Email", "Courier"] = "In person"
    executed_at: str | None = Field(default=None, max_length=120)
    witness1: str | None = Field(default=None, max_length=120)
    witness2: str | None = Field(default=None, max_length=120)
    notes: str | None = Field(default=None, max_length=500)
    registration: RegistrationIn | None = None
    paper_file_ids: list[str] = Field(min_length=1)  # REQ-535: the signed agreement copy is required
    override_reason: str | None = Field(default=None, max_length=300)
    preview: bool = False


@router.post("/{booking_id}/agreement")
async def agreement_done(
    booking_id: str, body: AgreementIn, request: Request, user: dict = Depends(require_any(*MARK))
):
    b = await _load(booking_id, user)
    await _papers_exist(b, body.paper_file_ids + (body.registration.registration_file_ids if body.registration else []))
    d = body.model_dump()
    d["registration"] = _reg_paise(d["registration"])
    return await AG.save(b, user, d, body.preview)


@router.post("/{booking_id}/agreement/registration")
async def agreement_registration(
    booking_id: str, body: RegistrationIn, request: Request, user: dict = Depends(require_any(*MARK))
):
    b = await _load(booking_id, user)
    await _papers_exist(b, body.registration_file_ids)
    return await AG.register(b, user, _reg_paise(body.model_dump()))


def _reg_paise(reg: dict | None) -> dict | None:
    """₹ in, paise stored (stamp duty / registration fee are facts, not bills)."""
    from services.money import to_paise

    if not reg:
        return reg
    for k in ("stamp_duty", "registration_fee"):
        v = reg.pop(k, None)
        reg[f"{k}_paise"] = to_paise(v) if v is not None else None
    return reg


async def _papers_exist(b: dict, ids: list[str]) -> None:
    from utils import ApiError

    if not ids:
        return
    n = await db.files.count_documents({"id": {"$in": ids}, "company_id": b["company_id"], "is_active": {"$ne": False}})
    if n != len(set(ids)):
        raise ApiError(422, "An agreement paper was not found — upload it again", "VALIDATION_ERROR")


@router.get("/agreement-desk/list")
async def agreement_desk(
    project_id: str | None = None,
    block_id: str | None = None,
    status: str | None = None,
    family: bool | None = None,
    format: Literal["json", "xlsx", "pdf"] = "json",
    counts_only: bool = False,
    user: dict = Depends(require_any("sales.agreement.view", *MARK)),
):
    """REQ-541: the Agreement desk (Excel / Elite PDF via `format`). counts_only: just the Home strip's figures (5S S2)."""
    if project_id:
        ensure_project_access(user, project_id)  # WPS: a project outside the scope is 404
    from fastapi import Response

    d = await AG.desk(user, project_id, block_id, status, family)
    if counts_only:
        return {"counts": d["counts"], "account_beyond_cap_count": d.get("account_beyond_cap_count", 0)}
    if format == "xlsx":
        mt = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        hdr = {"Content-Disposition": 'attachment; filename="agreement-desk.xlsx"'}
        return Response(AG.desk_xlsx(d["items"]), media_type=mt, headers=hdr)
    if format == "pdf":
        co = await db.companies.find_one({"id": user["company_id"]}, {"_id": 0}) or {}
        hdr = {"Content-Disposition": 'attachment; filename="agreement-desk.pdf"'}
        return Response(AG.desk_pdf(d["items"], co, d["counts"]), media_type="application/pdf", headers=hdr)
    return d
