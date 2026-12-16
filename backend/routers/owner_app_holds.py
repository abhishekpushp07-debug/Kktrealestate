"""BKA3b (MASTER_PLAN P09): flat holds on the owner-app API, /api/owner-app/v1/sales. Thin wrappers over the website's
own A3 status route (inventory.set_status → flat_status.change: the one rule set, race-safe on status + version) and
its undo. Changed → the website's body unchanged; the one flat skipped → 409 with the website's own skip code + reason
(403 PERMISSION_DENIED for PERMISSION), never stored; "already held by you for this customer" → 200 with the current
hold, not stored (a lost-response retry looks like success)."""

from fastapi import APIRouter, Depends, Query, Request, Response
from pydantic import Field

from core.errors import ApiError
from db import db
from routers import inventory as IV
from routers import master as MA
from routers.owner_app import reader, web_user
from routers.owner_app_sales import list_params, need
from routers.owner_app_writer import Unstored, model, run, writer
from utils import StrictModel

router = APIRouter(prefix="/owner-app/v1/sales", tags=["owner-app"])
_MASTER = next(r.endpoint for r in MA.router.routes if r.path == "/master/hold-reasons" and "GET" in r.methods)


class HoldIn(StrictModel):
    reason_id: str | None = None
    note: str | None = Field(default=None, max_length=500)
    for_customer_id: str | None = None
    for_user_id: str | None = None
    hold_days: int | None = Field(default=None, ge=1, le=365)
    expires_at: str | None = None
    version: int | None = None


class ReleaseIn(StrictModel):
    note: str | None = Field(default=None, max_length=500)
    version: int | None = None


class UndoTokenIn(StrictModel):
    token: str = Field(min_length=1, max_length=200)


@router.get("/hold-reasons")
async def hold_reasons(request: Request, response: Response, page: int = Query(1, ge=1),
                       page_size: int = Query(20, ge=1, le=200), d=Depends(reader)):  # fmt: skip
    """GET /api/master/hold-reasons for this person (masters.hold_reason.view)."""
    wu = web_user(d[1])
    need(wu, "masters.hold_reason.view")
    return await _MASTER(request, response, list_params(page, page_size), False, wu)


async def _hold(flat_id: str, wu: dict) -> dict:
    card = await IV.flat_card(flat_id, wu)
    return {k: card.get(k) for k in ("id", "flat_number", "status", "version", "detail")}


@router.get("/flats/{flat_id}/hold")
async def current_hold(flat_id: str, d=Depends(reader)):
    """The flat's status and hold as the website's flat card shows it to this person (no detail without the
    real-status right; a masked flat never says why)."""
    wu = web_user(d[1])
    need(wu, "masters.project.view")
    return await _hold(flat_id, wu)


def _refuse(res: dict) -> None:
    """The website's own skip for the one flat → an error answer (none is kept by the key)."""
    s = res["skipped"][0]
    if s["code"] == "PERMISSION":
        raise ApiError(403, s["reason"], "PERMISSION_DENIED", {"skipped": s})
    raise ApiError(409, f"Flat {s.get('flat_number')} {s['reason']}", s["code"], {"skipped": s})


async def _set(request: Request, wu: dict, flat_id: str, status: str, b) -> dict:
    need(wu, *IV._STATUS_PERMS)
    body = {"flat_ids": [flat_id], "status": status, "note": b.note}
    if b.version is not None:
        body["versions"] = {flat_id: b.version}
    if status == "Hold":
        body |= {k: getattr(b, k) for k in ("reason_id", "for_customer_id", "for_user_id", "hold_days", "expires_at")}
    return await IV.set_status(IV.StatusIn(**body), request, wu)


@router.post("/flats/{flat_id}/hold")
async def hold(flat_id: str, request: Request, body: dict, d=Depends(writer)):
    """POST /api/inventory/status {status: Hold} for this one flat (inventory.hold.create; the website's reason rule)."""
    wu = web_user(d[1])

    async def call():
        b = model(HoldIn, body)
        res = await _set(request, wu, flat_id, "Hold", b)
        if res["changed"]:
            return res
        f = await db.flats.find_one({"id": flat_id, "company_id": wu["company_id"]}, {"_id": 0, "status": 1, "hold": 1})
        h = (f or {}).get("hold") or {}
        mine = h.get("for_user_id") == (b.for_user_id or wu["id"]) and h.get("for_customer_id") == b.for_customer_id
        if res["skipped"][0]["code"] == "NO_CHANGE" and (f or {}).get("status") == "Hold" and mine:
            raise Unstored(await _hold(flat_id, wu))
        _refuse(res)

    return await run(request, d, call)


@router.post("/flats/{flat_id}/release")
async def release(flat_id: str, request: Request, body: dict, d=Depends(writer)):
    """POST /api/inventory/status {status: Available}: the holder, or inventory.hold.release_any, as on the website."""
    wu = web_user(d[1])

    async def call():
        res = await _set(request, wu, flat_id, "Available", model(ReleaseIn, body))
        return res if res["changed"] else _refuse(res)

    return await run(request, d, call)


@router.post("/flats/{flat_id}/undo")
async def undo(flat_id: str, request: Request, body: dict, d=Depends(writer)):
    """POST /api/inventory/status/undo: the token from this person's hold / release answer, inside the website's window."""
    wu = web_user(d[1])

    async def call():
        need(wu, *IV._STATUS_PERMS)
        b = model(UndoTokenIn, body)
        u = await db.flat_status_undo.find_one({"token": b.token, "user_id": wu["id"]}, {"_id": 0, "items.flat_id": 1})
        if u and flat_id not in {i.get("flat_id") for i in u.get("items") or []}:
            raise ApiError(410, "Undo has expired", "UNDO_EXPIRED")  # another flat's token: the website's own answer
        res = await IV.undo_status(IV.UndoIn(token=b.token), request, wu)
        return res if res["restored"] else _refuse(res)

    return await run(request, d, call)
