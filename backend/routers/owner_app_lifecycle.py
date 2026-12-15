"""BKA-LIFE L1 (MASTER_PLAN P14): cancel, agreement-signed (+ correct), the agreement reads and the other-charges demand
on the owner-app API, /api/owner-app/v1/sales/bookings/{id}/… Thin wrappers (BKA D1) over routers/bookings.py and
routers/agreement.py, called in-process untouched, with the website's own body models and rights. Reads: the reader
lane. Writes: the writer lane (owner-app idempotency, `after.via = owner_app`) and the PIN stamp (D3) — one stamp per
attempt that reaches the handler; a stored answer replays without one. No booking or money logic here."""

from fastapi import APIRouter, Depends, Request

from routers import agreement as AGR
from routers import bookings as BK
from routers.owner_app import reader, web_user
from routers.owner_app_booking_read import jsonable, sent
from routers.owner_app_bookings import consume_pin
from routers.owner_app_sales import need
from routers.owner_app_writer import model, run, writer

router = APIRouter(prefix="/owner-app/v1/sales", tags=["owner-app"])


@router.get("/bookings/{booking_id}/cancellation-preview")
async def cancellation_preview(booking_id: str, deduction: float | None = None, d=Depends(reader)):
    """GET /api/bookings/{id}/cancellation-preview (sales.booking.cancel)."""
    wu = web_user(d[1])
    need(wu, "sales.booking.cancel")
    return sent(jsonable(await BK.cancellation_preview_ep(booking_id, deduction, wu)))


@router.get("/bookings/{booking_id}/agreement")
async def agreement(booking_id: str, d=Depends(reader)):
    """GET /api/bookings/{id}/agreement (sales.agreement.view or the agreement markers)."""
    wu = web_user(d[1])
    need(wu, "sales.agreement.view", *AGR.MARK)
    return sent(jsonable(await AGR.agreement_card(booking_id, wu)))


def _write(right: str, body_model, handler, what: str):
    async def ep(booking_id: str, request: Request, body: dict, d=Depends(writer)):
        wu = web_user(d[1])

        async def call():
            need(wu, right)
            b = model(body_model, body)
            await BK._load(booking_id, wu)  # the website's own load: company + project scope, before the PIN is spent
            await consume_pin(d[0], what)
            return await handler(booking_id, b, request, wu)

        return await run(request, d, call)

    return ep


router.post("/bookings/{booking_id}/cancel", summary="POST /api/bookings/{id}/cancel (sales.booking.cancel) + PIN")(
    _write("sales.booking.cancel", BK.CancelIn, BK.cancel_booking, "this cancellation"))  # fmt: skip
router.post("/bookings/{booking_id}/agreement-signed",
            summary="POST /api/bookings/{id}/agreement-signed (sales.booking.create) + PIN")(
    _write("sales.booking.create", BK.AgreementSignedIn, BK.mark_agreement_signed, "this agreement"))  # fmt: skip
router.post("/bookings/{booking_id}/agreement-signed/correct",
            summary="POST /api/bookings/{id}/agreement-signed/correct (sales.booking.create) + PIN")(
    _write("sales.booking.create", BK.SignedCorrectIn, BK.correct_agreement_signed, "this correction"))  # fmt: skip
router.post("/bookings/{booking_id}/other-charges/demand",
            summary="POST /api/bookings/{id}/other-charges/demand (finance.demand.create) + PIN")(
    _write("finance.demand.create", BK.ManualChargeDemandIn, BK.demand_other_charge, "this demand"))  # fmt: skip
