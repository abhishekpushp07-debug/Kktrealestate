"""BKA-LIFE L3 (MASTER_PLAN P14): refunds on the owner-app API — the booking's refunds, the refunds list and refund pay
(+ PIN), under /api/owner-app/v1/sales/…. Thin wrappers (BKA D1) over routers/bookings.py and routers/propagation.py,
called in-process untouched, with the website's own body model and rights; the handler's own order of checks gives the
website's exact refusal. Reads: the reader lane. Pay: the writer lane (owner-app idempotency, `after.via = owner_app`)
and the PIN stamp (D3), spent per attempt that reaches the handler. Transfer, swap and complete are in
owner_app_lifecycle (the L1 factory). No refund or money logic here."""

from fastapi import APIRouter, Depends, Query, Request

from routers import bookings as BK
from routers import propagation as PR
from routers.owner_app import reader, web_user
from routers.owner_app_booking_read import jsonable, sent
from routers.owner_app_bookings import consume_pin
from routers.owner_app_payments import _lp
from routers.owner_app_sales import need
from routers.owner_app_writer import model, run, writer

router = APIRouter(prefix="/owner-app/v1/sales", tags=["owner-app"])
VIEW = "finance.refund.view"


@router.get("/bookings/{booking_id}/refunds")
async def booking_refunds(booking_id: str, d=Depends(reader)):
    """GET /api/bookings/{id}/refunds (finance.refund.view)."""
    wu = web_user(d[1])
    need(wu, VIEW)
    return sent(jsonable(await BK.booking_refunds(booking_id, user=wu)))


@router.get("/refunds")
async def refunds(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=200),
                  search: str | None = Query(None, max_length=100), sort: str = "name", cursor: str | None = None,
                  limit: int | None = Query(None, ge=1, le=100), status: str | None = None,
                  project_id: str | None = None, d=Depends(reader)):  # fmt: skip
    """GET /api/refunds (finance.refund.view), its own query."""
    wu = web_user(d[1])
    need(wu, VIEW)
    res = await PR.list_refunds(_lp(page, page_size, search, sort, cursor, limit), status, project_id, user=wu)
    return sent(jsonable(res))


@router.post("/refunds/{refund_id}/pay", summary="POST /api/refunds/{id}/pay (finance.refund.pay) + PIN")
async def pay_refund(refund_id: str, request: Request, body: dict, d=Depends(writer)):
    wu = web_user(d[1])

    async def call():
        need(wu, "finance.refund.pay")
        b = model(PR.RefundPayIn, body)
        await consume_pin(d[0], "this refund payment")
        return await PR.pay_refund_ep(refund_id, b, request, wu)

    return await run(request, d, call)
