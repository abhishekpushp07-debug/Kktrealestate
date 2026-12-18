"""BKA-LIFE L1 (MASTER_PLAN P14): cancel, agreement-signed (+ correct), the agreement read and the other-charges demand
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
            await consume_pin(d[0], what)  # the handler's own order of checks gives the website's exact refusal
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
router.post("/bookings/{booking_id}/transfer", summary="POST /api/bookings/{id}/transfer (sales.booking.transfer) + PIN")(
    _write("sales.booking.transfer", BK.TransferIn, BK.transfer_booking, "this transfer"))  # BKA-LIFE L3  # fmt: skip
router.post("/bookings/{booking_id}/swap", summary="POST /api/bookings/{id}/swap (sales.booking.transfer) + PIN")(
    _write("sales.booking.transfer", BK.SwapIn, BK.swap_bookings, "this swap"))  # BKA-LIFE L3  # fmt: skip
router.post("/bookings/{booking_id}/complete", summary="POST /api/bookings/{id}/complete (sales.booking.edit) + PIN")(
    _write("sales.booking.edit", BK.CompleteIn, BK.complete_booking, "this completion"))  # BKA-LIFE L3  # fmt: skip
