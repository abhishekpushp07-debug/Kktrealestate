"""EL1 (REQ-1370…1372, 1385): Settings → Emergency Lock, the Owner's codes. Home company only (others: 404)."""

import asyncio
import re

from fastapi import APIRouter, Depends, Request
from pydantic import Field

from core import company_scope as cs
from core.passwords import averify_password
from core.types import now_iso
from db import db
from deps import enforce_rate_limit, get_current_user
from services import emergency_lock as EL
from services import staff_auth as S
from utils import ApiError, StrictModel, client_ip, write_audit

router = APIRouter(prefix="/emergency-lock", tags=["settings"], include_in_schema=False)  # EL2: not in OpenAPI
BAD = "Choose another lock code"


async def owner(user: dict = Depends(get_current_user)) -> dict:
    if user.get("company_id") != await EL.home():
        raise ApiError(*EL.NOT_FOUND)
    if not S.is_owner(user):
        raise ApiError(403, "Only the Owner can open this", "OWNER_ONLY")
    return user


@router.get("")
async def status(user: dict = Depends(owner)):
    with cs.platform("EL: the card reads only whether codes exist"):
        row = await db.el_codes.find_one({"company_id": user["company_id"]}, {"_id": 0, "fp": 1, "set_at": 1})
    ok = bool(row) and row.get("fp") == EL.fingerprint()
    return {"set": ok, "set_again": bool(row) and not ok, "set_at": (row or {}).get("set_at") if ok else None}


class CodesIn(StrictModel):
    password: str = Field(max_length=200)
    lock_code: str = Field(max_length=6)
    unlock_code: str = Field(max_length=10)


@router.put("")
async def save(body: CodesIn, request: Request, user: dict = Depends(owner)):
    """REQ-1370/1371: only peppered bcrypt hashes are stored; trivial or staff-PIN-equal lock codes are refused."""
    await enforce_rate_limit(f"el-set:{user['id']}", 5, 900)
    cid = user["company_id"]
    me = await db.users.find_one({"id": user["id"], "company_id": cid}, {"_id": 0, "password_hash": 1})
    if not (me or {}).get("password_hash") or not await averify_password(body.password, me["password_hash"]):
        raise ApiError(403, "Password is wrong", "WRONG_PASSWORD")
    lock, unlock = body.lock_code, body.unlock_code
    if not re.fullmatch(r"\d{6}", lock) or EL.trivial(lock):
        raise ApiError(422, BAD, "BAD_LOCK_CODE")
    if not re.fullmatch(r"\d{10}", unlock) or EL.trivial(unlock) or unlock.startswith(lock):
        raise ApiError(422, "Choose another unlock code", "BAD_UNLOCK_CODE")
    pins = await db.users.find(
        {"company_id": cid, "pin_hash": {"$nin": [None, ""]}}, {"_id": 0, "pin_hash": 1}
    ).to_list(None)
    same = await asyncio.gather(*(asyncio.to_thread(S.verify_pin, lock, p["pin_hash"]) for p in pins))  # off the loop
    if any(same):  # REQ-1371: never equal to a staff PIN (never says why)
        raise ApiError(422, BAD, "BAD_LOCK_CODE")
    with cs.platform("EL: the Owner sets the codes"):
        await db.el_codes.update_one(
            {"company_id": cid},
            {
                "$set": {
                    "company_id": cid,
                    "lock": await S.ahash_pin(EL._prep(lock)),
                    "unlock": await S.ahash_pin(EL._prep(unlock)),
                    "fp": EL.fingerprint(),
                    "set_at": now_iso(),
                    "set_by": user["id"],
                }
            },  # fmt: skip
            upsert=True,
        )
    await write_audit(user, "el.codes_set", "company", cid, after={"title": "Emergency Lock codes set"},
                      ip=client_ip(request), company_id=cid)  # fmt: skip
    return {"set": True}
