"""BKA3c (MASTER_PLAN P10): booking create on the owner-app API, /api/owner-app/v1/sales. The website's create handler
(bookings.create_booking, with its @transactional runner, unit of work, compensators, lead conversion and after-commit
letters) runs in-process untouched; the app adds the writer lane and the PIN stamp: a create needs a fresh /unlock
(≤ 120 s), consumed once with one findOneAndUpdate, so one PIN = one attempt that reaches the handler."""

from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, Query, Request

from core.errors import ApiError
from db import db
from routers import bookings as BK
from routers import customers as CU
from routers import parking as PK
from routers import pricing as PRC
from routers import settings as ST
from routers.owner_app import reader, web_user
from routers.owner_app_sales import list_params, need
from routers.owner_app_writer import model, run, writer

router = APIRouter(prefix="/owner-app/v1/sales", tags=["owner-app"])
PIN_S = 120  # REQ-1513


@router.get("/settings/bookings")
async def booking_settings(d=Depends(reader)):
    """GET /api/settings/bookings (the "Include cash in agreement value?" pop-up setting)."""
    return await ST.booking_settings(web_user(d[1]))


@router.get("/parking")
async def parking(project_id: str | None = None, status: str | None = None, page: int = Query(1, ge=1),
                  page_size: int = Query(200, ge=1, le=200), d=Depends(reader)):  # fmt: skip
    """GET /api/parking?project_id= (the wizard's parking step; masters.flat.view)."""
    wu = web_user(d[1])
    need(wu, "masters.flat.view")
    return await PK.list_slots(list_params(page, page_size), project_id, status, None, wu)


@router.get("/sales-users")
async def sales_users(d=Depends(reader)):
    """GET /api/customers/rm-options (the wizard's "Sales person" choices; sales.customer.view)."""
    wu = web_user(d[1])
    need(wu, "sales.customer.view")
    return await CU.rm_options(wu)


@router.post("/parking/{slot_id}/attach")
async def parking_attach(slot_id: str, request: Request, body: dict, d=Depends(writer)):
    """POST /api/parking/{id}/attach {flat_id} (masters.flat.edit)."""
    wu = web_user(d[1])

    async def call():
        need(wu, "masters.flat.edit")
        return await PRC.attach_slot(slot_id, model(PRC.AttachIn, body), request, wu)

    return await run(request, d, call)


@router.post("/parking/{slot_id}/detach")
async def parking_detach(slot_id: str, request: Request, d=Depends(writer)):
    """POST /api/parking/{id}/detach (masters.flat.edit)."""
    wu = web_user(d[1])

    async def call():
        need(wu, "masters.flat.edit")
        return await PRC.detach_slot(slot_id, request, wu)

    return await run(request, d, call)


async def consume_pin(link: dict, what: str = "this booking") -> None:
    """REQ-1513: the /unlock stamp, ≤ 120 s old, taken once (atomic): two creates on one stamp → one gets it."""
    got = await db.owner_app_links.find_one_and_update(
        {"id": link["id"], "company_id": link["company_id"], "status": "linked",
         "pin_ok_at": {"$gte": datetime.now(UTC) - timedelta(seconds=PIN_S)}},
        {"$unset": {"pin_ok_at": ""}}, projection={"_id": 1},
    )  # fmt: skip
    if not got:
        raise ApiError(401, f"Enter your PIN to confirm {what}", "PIN_REQUIRED")


@router.post("/bookings", status_code=201)
async def create(request: Request, body: dict, d=Depends(writer)):
    """POST /api/bookings (sales.booking.create, BookingIn): the website's own create, after a fresh PIN."""
    wu = web_user(d[1])

    async def call():
        need(wu, "sales.booking.create")
        b = model(BK.BookingIn, body)
        await consume_pin(d[0])  # after the rights and the body: the attempt now reaches the handler
        return await BK.create_booking(b, request, wu)

    return await run(request, d, call, 201)
