"""BKA-LIFE L2 (MASTER_PLAN P14): waivers on the owner-app API, /api/owner-app/v1/sales/waivers… and
/api/owner-app/v1/sales/waiver-register. Thin wrappers (BKA D1) over routers/waivers.py, called in-process untouched,
with the website's own body models and rights; the handler's own order of checks gives the website's exact refusal.
Reads: the reader lane. Writes: the writer lane (owner-app idempotency, `after.via = owner_app`); the PIN stamp (D3)
on approve only — request, reject and cancel take none (the requirement's decision). No waiver or money logic here.
The credit-note PDF is a document kind (owner_app_documents: credit_note)."""

from fastapi import APIRouter, Depends, Request

from routers import waivers as WV
from routers.owner_app import reader, web_user
from routers.owner_app_booking_read import jsonable, sent
from routers.owner_app_bookings import consume_pin
from routers.owner_app_sales import need
from routers.owner_app_writer import model, run, writer

router = APIRouter(prefix="/owner-app/v1/sales", tags=["owner-app"])


@router.get("/waivers")
async def waivers(booking_id: str | None = None, status: str | None = None, d=Depends(reader)):
    """GET /api/waivers (finance.waiver.view), the same filters."""
    wu = web_user(d[1])
    need(wu, "finance.waiver.view")
    return sent(jsonable(await WV.list_waivers(booking_id, status, user=wu)))


@router.get("/waiver-register")
async def waiver_register(request: Request, status: str | None = None, from_date: str | None = None,
                          to_date: str | None = None, project_id: str | None = None, d=Depends(reader)):  # fmt: skip
    """GET /api/reports/waiver-register (reports.waiver_register.view), its JSON answer."""
    wu = web_user(d[1])
    need(wu, "reports.waiver_register.view")
    return await WV.waiver_register(request, status, from_date, to_date, project_id, None, user=wu)


@router.post("/waivers", summary="POST /api/waivers (finance.waiver.request); PIN when the website self-approves it")
async def request_waiver(request: Request, body: dict, d=Depends(writer)):
    wu = web_user(d[1])

    async def call():
        need(wu, "finance.waiver.request")
        b = model(WV.WaiverIn, body)
        if WV._is_owner(wu):  # REQ-251: the Owner's own request is approved at once — it changes dues
            await consume_pin(d[0], "this waiver (approved at once)")
        return await WV.request_waiver(b, request, wu)

    return await run(request, d, call, 201)


@router.post("/waivers/{waiver_id}/approve", summary="POST /api/waivers/{id}/approve (finance.waiver.approve) + PIN")
async def approve_waiver(waiver_id: str, request: Request, d=Depends(writer)):
    wu = web_user(d[1])

    async def call():
        need(wu, "finance.waiver.approve")
        await consume_pin(d[0], "this waiver approval")
        return await WV.approve_waiver(waiver_id, request, wu)

    return await run(request, d, call)


@router.post("/waivers/{waiver_id}/reject", summary="POST /api/waivers/{id}/reject (finance.waiver.approve), no PIN")
async def reject_waiver(waiver_id: str, request: Request, body: dict, d=Depends(writer)):
    wu = web_user(d[1])

    async def call():
        need(wu, "finance.waiver.approve")
        return await WV.reject_waiver(waiver_id, model(WV.ReasonIn, body), request, wu)

    return await run(request, d, call)


@router.post("/waivers/{waiver_id}/cancel", summary="POST /api/waivers/{id}/cancel (finance.waiver.cancel) + PIN")
async def cancel_waiver(waiver_id: str, request: Request, body: dict, d=Depends(writer)):
    wu = web_user(d[1])

    async def call():
        need(wu, "finance.waiver.cancel")
        b = model(WV.ReasonIn, body)
        await consume_pin(d[0], "this waiver cancel (it reverses the credits)")
        return await WV.cancel_waiver(waiver_id, b, request, wu)

    return await run(request, d, call)
