"""MC2 public sign-up (REQ-1018…1026) and Owner PIN reset by email (REQ-1032/1033). Off unless COMPANY_SIGNUP_ENABLED."""

import os

from fastapi import APIRouter, Depends, Request, Response
from pydantic import Field

from core import company_scope as cs
from deps import enforce_rate_limit
from routers.auth import _token_response
from services import company_signup as CS
from services import company_template as T
from utils import ApiError, StrictModel, client_ip

router = APIRouter(prefix="/signup", tags=["signup"])


class StartIn(StrictModel):
    company_name: str = Field(max_length=120)
    state: str = Field(max_length=60)
    full_name: str = Field(max_length=120)
    phone: str = Field(max_length=20)
    email: str = Field(max_length=200)
    pin: str = Field(max_length=6)
    pin_confirm: str = Field(max_length=6)
    digits: str = Field(max_length=4)


class VerifyIn(StrictModel):
    request_id: str = Field(max_length=64)
    code: str = Field(max_length=6)


class OwnerResetIn(StrictModel):
    company_code: str = Field(max_length=10)
    phone: str = Field(max_length=20)


class OwnerResetConfirmIn(StrictModel):
    token: str = Field(max_length=100)
    pin: str = Field(max_length=6)
    pin_confirm: str = Field(max_length=6)


def _on():
    if not CS.enabled():
        raise ApiError(404, "Not found", "NOT_FOUND")


@router.get("/meta")
async def meta():
    return {"enabled": CS.enabled(), "states": list(T.STATES) if CS.enabled() else []}


@router.get("/code", dependencies=[Depends(_on)])  # before body/query checks: off means 404 for any request
async def code_check(request: Request, name: str = "", digits: str = ""):
    await enforce_rate_limit(f"public:signup-code:{client_ip(request)}", 60, 60)
    code = CS.full_code(name, digits)
    return {"code": code, "available": bool(code) and await CS.code_available(code)}


@router.post("/start", dependencies=[Depends(_on)])
async def start(body: StartIn, request: Request):
    ip = client_ip(request)
    await enforce_rate_limit(f"public:signup:{ip}", 10, 3600)
    return await CS.start(body.model_dump(), ip)


@router.post("/verify", dependencies=[Depends(_on)])
async def verify(body: VerifyIn, request: Request, response: Response):
    ip = client_ip(request)
    await enforce_rate_limit(f"public:signup-verify:{ip}", 30, 600)
    owner = await CS.verify(body.request_id, body.code, ip)
    with cs.use_company(owner["company_id"], "mc2.signup_session"):  # the same user payload as staff sign-in
        out = await _token_response(owner, request, response)
    out["company_code"] = await _code(owner["company_id"])
    return out


async def _code(cid: str) -> str | None:
    from db import db

    c = await db.companies.find_one({"id": cid}, {"_id": 0, "company_code": 1})
    return (c or {}).get("company_code")


@router.post("/owner-reset")
async def owner_reset(body: OwnerResetIn, request: Request):
    await enforce_rate_limit(f"public:owner-reset:{client_ip(request)}", 5, 600)
    base = os.environ.get("ERP_PUBLIC_URL") or str(request.base_url)
    await CS.request_owner_reset(body.company_code, body.phone, base)
    return {"message": "If this is the Owner's number, a link has been sent"}


@router.post("/owner-reset/confirm")
async def owner_reset_confirm(body: OwnerResetConfirmIn, request: Request):
    await enforce_rate_limit(f"public:owner-reset-confirm:{client_ip(request)}", 10, 600)
    await CS.confirm_owner_reset(body.token, body.pin, body.pin_confirm, client_ip(request))
    return {"message": "PIN changed — sign in with your new PIN"}
