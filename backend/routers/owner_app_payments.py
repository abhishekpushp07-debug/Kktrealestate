"""BKA5a (MASTER_PLAN P12): payments on the owner-app API, /api/owner-app/v1/sales/payments… Thin wrappers (BKA D1)
over routers/payments.py, called in-process untouched, with the website's own body models and rights. Reads: the reader
lane. Writes (record, clear, bounce, reverse): the writer lane (owner-app idempotency, `after.via = owner_app`) and the
PIN stamp (D3, ≤ 120 s, one stamp per attempt that reaches the handler; a stored answer replays without one). No money
logic here: share, P5, bank + reference, dates, booking_lock, receipt numbers and allocation are the website's."""

from datetime import date as Date

from fastapi import APIRouter, Depends, Query, Request, Response

from db import db
from deps import ensure_project_access
from models_out import PaymentsOut, PaymentsOutPage
from routers import master as MA
from routers import payments as PY
from routers.owner_app import reader, web_user
from routers.owner_app_booking_read import jsonable, parts, sent
from routers.owner_app_bookings import consume_pin
from routers.owner_app_sales import as_website, need
from routers.owner_app_writer import model, run, writer
from utils import ListParams, get_or_404

router = APIRouter(prefix="/owner-app/v1/sales", tags=["owner-app"])
VIEW = "finance.payment.view"


def _lp(page, page_size, search, sort, cursor, limit) -> ListParams:
    return ListParams(page=page, page_size=page_size, search=search, sort=sort, include_inactive=False, cursor=cursor,
                      limit=limit, format=None, with_total=None, fields=None, include=None, exact=False)  # fmt: skip


class Filters:
    """GET /api/payments' own query (its ListParams and filters), for the list and the summary."""

    def __init__(self, page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=200),
                 search: str | None = Query(None, max_length=100), sort: str = "name", cursor: str | None = None,
                 limit: int | None = Query(None, ge=1, le=100), project_id: str | None = None,
                 block_id: str | None = None, booking_id: str | None = None, customer_id: str | None = None,
                 status: str | None = None, payment_category: str | None = None, payment_mode_id: str | None = None,
                 date_from: Date | None = None, date_to: Date | None = None, unreplaced: bool = False):  # fmt: skip
        self.lp = _lp(page, page_size, search, sort, cursor, limit)
        self.args = (project_id, block_id, booking_id, customer_id, status, payment_category, payment_mode_id,
                     date_from, date_to)  # fmt: skip
        self.unreplaced = unreplaced


@router.get("/payments")
async def list_payments(f: Filters = Depends(), part: str | None = None, d=Depends(reader)):
    """GET /api/payments (finance.payment.view); its items in parts."""
    wu = web_user(d[1])
    need(wu, VIEW)
    res = await PY.list_payments(f.lp, *f.args, wu, unreplaced=f.unreplaced)
    return sent(parts(as_website(PaymentsOutPage, res), ("items",), part, "payments"))


@router.get("/payments/summary")
async def summary(f: Filters = Depends(), d=Depends(reader)):
    """GET /api/payments/summary (finance.payment.view): totals by status for the same filters."""
    wu = web_user(d[1])
    need(wu, VIEW)
    return sent(jsonable(await PY.payments_summary(f.lp, *f.args, unreplaced=f.unreplaced, user=wu)))


@router.get("/payments/demands")
async def demands(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=200),
                  search: str | None = Query(None, max_length=100), sort: str = "name", cursor: str | None = None,
                  limit: int | None = Query(None, ge=1, le=100), status: str | None = None,
                  project_id: str | None = None, block_id: str | None = None, part: str | None = None,
                  d=Depends(reader)):  # fmt: skip
    """GET /api/payments/demands (finance.demand.view): open demands; items in parts."""
    wu = web_user(d[1])
    need(wu, "finance.demand.view")
    res = await PY.list_open_demands(
        _lp(page, page_size, search, sort, cursor, limit), status, project_id, block_id, wu
    )
    return sent(parts(jsonable(res), ("items",), part, "pay-demands"))


@router.get("/payments/cheques-in-hand")
async def cheques_in_hand(part: str | None = None, d=Depends(reader)):
    """GET /api/payments/cheques-in-hand (finance.payment.view); items in parts."""
    wu = web_user(d[1])
    need(wu, VIEW)
    return sent(parts(jsonable(await PY.cheques_in_hand(wu)), ("items",), part, "cheques"))


@router.get("/payments/{payment_id}")
async def detail(payment_id: str, d=Depends(reader)):
    """GET /api/payments/{id} (finance.payment.view; another project's → 404)."""
    wu = web_user(d[1])
    need(wu, VIEW)
    return sent(as_website(PaymentsOut, await PY.get_payment(payment_id, wu)))


@router.post("/payments/allocation-preview")
async def allocation_preview(body: dict, d=Depends(reader)):
    """POST /api/payments/allocation-preview (finance.payment.create): what an auto receipt would settle; no write."""
    wu = web_user(d[1])
    need(wu, "finance.payment.create")
    return sent(jsonable(await PY.allocation_preview(model(PY.AllocationPreviewIn, body), wu)))


async def _master(kind: str, feat: str, request: Request, response: Response, page: int, page_size: int, d) -> dict:
    """GET /api/master/{kind} (read only, active items): the website's own list handler."""
    wu = web_user(d[1])
    need(wu, f"masters.{feat}.view")
    ep = next(r.endpoint for r in MA.router.routes if r.path == f"/master/{kind}" and "GET" in r.methods)
    return await ep(request, response, _lp(page, page_size, None, "name", None, None), False, wu)


@router.get("/payment-modes")
async def payment_modes(request: Request, response: Response, page: int = Query(1, ge=1),
                        page_size: int = Query(20, ge=1, le=200), d=Depends(reader)):  # fmt: skip
    return await _master("payment-modes", "payment_mode", request, response, page, page_size, d)


@router.get("/bank-accounts")
async def bank_accounts(request: Request, response: Response, page: int = Query(1, ge=1),
                        page_size: int = Query(20, ge=1, le=200), d=Depends(reader)):  # fmt: skip
    return await _master("bank-accounts", "bank_account", request, response, page, page_size, d)


@router.post("/payments", status_code=201)
async def record(request: Request, body: dict, d=Depends(writer)):
    """POST /api/payments (finance.payment.create, PaymentIn) after a fresh PIN: the website's own handler (booking_lock,
    share and P5 rules, receipt number, allocation, ledger), untouched."""
    wu = web_user(d[1])

    async def call():
        need(wu, "finance.payment.create")
        b = model(PY.PaymentIn, body)
        await consume_pin(d[0], "this payment")
        return await PY.post_payment(b, request, wu, None)

    return await run(request, d, call, 201)


async def _cheque(request: Request, d, payment_id: str, right: str, handler, body: dict | None):
    wu = web_user(d[1])

    async def call():
        need(wu, right)
        b = model(PY.ReasonIn, body or {}) if body is not None else None
        p = await get_or_404(db.payments, payment_id, "Payment", {"company_id": wu["company_id"]})
        ensure_project_access(wu, p["project_id"])  # BKA5a: the app's project scope (PAY1: the website skips it here)
        await consume_pin(d[0], "this payment")
        return await (handler(payment_id, request, wu) if b is None else handler(payment_id, b, request, wu))

    return await run(request, d, call)


@router.post("/payments/{payment_id}/clear")
async def clear(payment_id: str, request: Request, d=Depends(writer)):
    """POST /api/payments/{id}/clear (finance.cheque.clear) after a fresh PIN."""
    return await _cheque(request, d, payment_id, "finance.cheque.clear", PY.clear_payment, None)


@router.post("/payments/{payment_id}/bounce")
async def bounce(payment_id: str, request: Request, body: dict, d=Depends(writer)):
    """POST /api/payments/{id}/bounce {reason} (finance.cheque.bounce) after a fresh PIN."""
    return await _cheque(request, d, payment_id, "finance.cheque.bounce", PY.bounce_payment, body)


@router.post("/payments/{payment_id}/reverse")
async def reverse(payment_id: str, request: Request, body: dict, d=Depends(writer)):
    """POST /api/payments/{id}/reverse {reason} (finance.payment.reverse) after a fresh PIN."""
    return await _cheque(request, d, payment_id, "finance.payment.reverse", PY.reverse_payment, body)
