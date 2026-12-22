"""LR1 (REQ-1880…1888): Settings → Admin → Launch reset. Only the Owner of the signed-in company; everyone else 403."""

from fastapi import APIRouter, Depends, Request
from pydantic import Field

from deps import bearer, get_current_user
from services import launch_reset as LR
from services import staff_auth as S
from utils import ApiError, StrictModel

router = APIRouter(prefix="/admin/launch-reset", tags=["settings"], include_in_schema=False)


async def launch_reset_owner(request: Request) -> dict:
    try:  # JRN-1255: no token, an owner-app key or any non-Owner: one answer, 403
        user = await get_current_user(request, await bearer(request))
    except ApiError as e:
        if e.status_code == 409:
            raise
        raise ApiError(403, "Only the Owner of this company can run Launch reset", "OWNER_ONLY") from None
    if not S.is_owner(user) or user.get("platform_acting") or not user.get("company_id"):
        raise ApiError(403, "Only the Owner of this company can run Launch reset", "OWNER_ONLY")
    return user


@router.get("")
async def preview(keep_setup: bool = True, user: dict = Depends(launch_reset_owner)):
    st = await LR.state(user["company_id"])
    return {"phrase": LR.phrase(st["code"]), "keep_setup": keep_setup, "state": st,
            **await LR.counts(user["company_id"], keep_setup)}  # fmt: skip


class RunIn(StrictModel):
    keep_setup: bool = True
    phrase: str = Field(max_length=80)
    pin: str = Field(max_length=12)


@router.post("/run")
async def run(body: RunIn, user: dict = Depends(launch_reset_owner)):
    return await LR.start(user, body.keep_setup, body.phrase, body.pin)


@router.get("/status")
async def status(user: dict = Depends(launch_reset_owner)):
    return await LR.state(user["company_id"])
