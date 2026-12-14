"""BKA3d (MASTER_PLAN P11): bookings read on the owner-app API, /api/owner-app/v1/sales/bookings… Thin wrappers (BKA D1):
owner-app key (reader lane, 409 while locked) → the website route's own require() → the website handler itself,
in-process, with web_user (its own ensure_project_access / project scope: 404 outside) → the same answer. No cache.
Size: ≤ 60 KB an answer. An answer's long lists come in parts (`part` / `next_part`): every part carries the whole
answer's other keys (totals, counts, head) unchanged; the lists, joined part after part, are the website's lists."""

from typing import Literal

import orjson
from fastapi import APIRouter, Depends, Query
from fastapi.encoders import jsonable_encoder

from models_out import BookingsOut, BookingsOutPage
from routers import bookings as BK
from routers.owner_app import reader, web_user
from routers.owner_app_sales import MAX_BYTES, as_website, need
from services import answer_cache as AC
from services import owner_app_reports as OR
from services.clock import today_iso
from services.p5_label import P5JSONResponse
from utils import ListParams

router = APIRouter(prefix="/owner-app/v1/sales/bookings", tags=["owner-app"])
VIEW = "sales.booking.view"


def _get(d, path: str):
    for k in path.split("."):
        d = d.get(k) if isinstance(d, dict) else None
    return d


def _put(d: dict, path: str, v) -> dict:
    k, _, rest = path.partition(".")
    return {**d, k: _put(d.get(k) or {}, rest, v) if rest else v}


def parts(res: dict, paths: tuple, part: str | None, level: str) -> dict:
    """One ≤ 60 KB part of `res`: its other keys as they are, and the next run of the lists at `paths` (in that order,
    one item at least). `next_part` opens the next part (null on the last)."""
    seq = [(p, x) for p in paths for x in (_get(res, p) or [])]
    start, _ = OR.cursor_offset(part, level)
    if start > len(seq):
        raise OR.bad("This part cursor is not valid for this answer — start again")
    head = res
    for p in paths:
        if isinstance(_get(res, p), list):
            head = _put(head, p, [])
    size, end = len(orjson.dumps(head)) + 128, start
    while end < len(seq):
        n = len(orjson.dumps(seq[end][1])) + 1
        if end > start and size + n > MAX_BYTES:
            break
        size, end = size + n, end + 1
    out = head
    for p in paths:
        if isinstance(_get(res, p), list):
            out = _put(out, p, [x for q, x in seq[start:end] if q == p])
    return {**out, "next_part": OR.cursor(level, end) if end < len(seq) else None}


def sent(x: dict) -> P5JSONResponse:
    """The answer, already JSON-ready, sent as the website's default response class renders it (one encode, not two)."""
    return P5JSONResponse(x, headers={"X-Answer": AC.LAST.get()})  # hit | miss | not_kept | live (labs)


PERSON = ("id", "company_id", "permissions", "project_scope", "role_id", "role_ids", "roles", "session_epoch",
          "is_active", "is_super_admin", "account_only", "p5_mode")  # fmt: skip


async def kept(route: str, args: tuple, link: dict, wu: dict, compute):
    """BKA3d answer cache (services/answer_cache): the lane (device, link, lock, rate limit) and the route's right ran
    fresh already; a booking route's project scope runs fresh here too. The key is this person as read now (rights,
    P5 mode, scope, session epoch), this link, the route and its arguments, and today's date."""
    if route != "list":
        await BK._load(args[0], wu)  # ensure_project_access fresh, as the website handler does (404 outside)
    person = tuple((k, repr(sorted(v) if isinstance(v := wu.get(k), list | set | tuple) else v)) for k in PERSON)
    key = (route, args, link["id"], person, today_iso())
    return await AC.answer(key, wu["company_id"], compute, lambda v: len(orjson.dumps(v)))


def jsonable(x) -> dict:
    """What FastAPI sends for a handler's plain dict (its jsonable_encoder), so parts are cut on the real bytes."""
    return jsonable_encoder(x)


@router.get("")
async def list_bookings(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=200),
                        search: str | None = Query(None, max_length=100), sort: str = "name",
                        cursor: str | None = None, limit: int | None = Query(None, ge=1, le=100),
                        project_id: str | None = None, block_id: str | None = None, status: str | None = None,
                        customer_id: str | None = None, date_from: str | None = None, date_to: str | None = None,
                        view: Literal["full", "compact"] = "full", part: str | None = None,
                        d=Depends(reader)):  # fmt: skip
    """GET /api/bookings for this person (search, filters, page / cursor, view as the website); its items in parts."""
    wu = web_user(d[1])
    need(wu, VIEW)
    lp = ListParams(page=page, page_size=page_size, search=search, sort=sort, include_inactive=False, cursor=cursor,
                    limit=limit, format=None, with_total=None, fields=None, include=None, exact=False)  # fmt: skip
    args = (page, page_size, search, sort, cursor, limit, project_id, block_id, status, customer_id, date_from,
            date_to, view)  # fmt: skip

    async def compute():
        res = await BK.list_bookings(lp, project_id, block_id, status, customer_id, date_from, date_to, view, wu)
        return as_website(BookingsOutPage, res)

    return sent(parts(await kept("list", args, d[0], wu, compute), ("items",), part, "bookings"))


async def _detail(booking_id: str, link: dict, wu: dict) -> dict:
    async def compute():
        return as_website(BookingsOut, await BK.get_booking(booking_id, wu))

    return await kept("detail", (booking_id,), link, wu, compute)


@router.get("/{booking_id}")
async def detail(booking_id: str, part: str | None = None, d=Depends(reader)):
    """GET /api/bookings/{id}; its demands then payments in parts."""
    wu = web_user(d[1])
    need(wu, VIEW)
    return sent(parts(await _detail(booking_id, d[0], wu), ("demands", "payments"), part, "booking"))


@router.get("/{booking_id}/demands")
async def demands(booking_id: str, part: str | None = None, d=Depends(reader)):
    """The booking page's demands table: GET /api/bookings/{id} → demands (as the website sends them), in parts."""
    wu = web_user(d[1])
    need(wu, VIEW)
    b = await _detail(booking_id, d[0], wu)
    return sent(parts({"booking_id": b["id"], "items": b.get("demands") or []}, ("items",), part, "demands"))


@router.get("/{booking_id}/actions")
async def actions(booking_id: str, d=Depends(reader)):
    """GET /api/bookings/{id}/actions: each action with None (allowed) or the website's refusal reason."""
    wu = web_user(d[1])
    need(wu, VIEW)
    return sent(jsonable(await BK.booking_actions(booking_id, wu)))


@router.get("/{booking_id}/plan-timeline")
async def plan_timeline(booking_id: str, part: str | None = None, d=Depends(reader)):
    wu = web_user(d[1])
    need(wu, VIEW)

    async def compute():
        return jsonable(await BK.booking_plan_timeline(booking_id, wu))

    return sent(parts(await kept("timeline", (booking_id,), d[0], wu, compute), ("rows",), part, "timeline"))


@router.get("/{booking_id}/ledger")
async def ledger(booking_id: str, part: str | None = None, d=Depends(reader)):
    """GET /api/bookings/{id}/ledger (finance.ledger.view): the booking head and total on every part, its rows in parts."""
    wu = web_user(d[1])
    need(wu, "finance.ledger.view")

    async def compute():
        return jsonable(await BK.ledger(booking_id, None, wu))

    return sent(parts(await kept("ledger", (booking_id,), d[0], wu, compute), ("rows",), part, "ledger"))


@router.get("/{booking_id}/cash-band")
async def cash_band(booking_id: str, d=Depends(reader)):
    """GET /api/bookings/{id}/cash-band: the website's own rule (WP5 B), its answer as is."""
    wu = web_user(d[1])
    need(wu, VIEW)
    return sent(jsonable(await BK.cash_band(booking_id, wu)))


@router.get("/{booking_id}/bundle")
async def bundle(booking_id: str, part: str | None = None, d=Depends(reader)):
    """GET /api/bookings/{id}/bundle: the booking page in one call; its long lists in parts."""
    wu = web_user(d[1])
    need(wu, VIEW)

    async def compute():
        return jsonable(await BK.booking_bundle(booking_id, wu))

    res = await kept("bundle", (booking_id,), d[0], wu, compute)
    return sent(
        parts(res, ("booking.demands", "booking.payments", "ledger.rows", "plan_timeline.rows"), part, "bundle")
    )


@router.get("/{booking_id}/cancellation-preview")
async def cancellation_preview(booking_id: str, deduction: float | None = None, d=Depends(reader)):
    wu = web_user(d[1])
    need(wu, "sales.booking.cancel")
    return sent(jsonable(await BK.cancellation_preview_ep(booking_id, deduction, wu)))


@router.get("/{booking_id}/refunds")
async def refunds(booking_id: str, part: str | None = None, d=Depends(reader)):
    wu = web_user(d[1])
    need(wu, "finance.refund.view")
    return sent(parts(jsonable(await BK.booking_refunds(booking_id, wu)), ("items",), part, "refunds"))
