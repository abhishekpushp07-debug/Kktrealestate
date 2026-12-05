"""MC2 Platform console (REQ-1035…1040): Platform Owner only (deps refuses everyone else). Company-level facts only —
never business records (Q-201); contacts masked."""

import re
import secrets

from fastapi import APIRouter, Depends, Query, Request
from pydantic import Field

from core import company_scope as cs
from db import db
from deps import get_current_user
from services import company_signup as CS
from services import staff_auth as S
from utils import ApiError, StrictModel, client_ip, now_iso, write_audit

router = APIRouter(prefix="/platform", tags=["platform"])
P = "MC2 platform console: company-level facts"


class ReasonIn(StrictModel):
    reason: str = Field(min_length=3, max_length=300)


async def _by_company(coll: str, match: dict, group: dict) -> dict:
    rows = await db[coll].aggregate([{"$match": match}, {"$group": {"_id": "$company_id", **group}}]).to_list(None)
    return {r["_id"]: r for r in rows}


@router.get("/companies")
async def companies(
    q: str = "", status: list[str] = Query(default=[]), state: list[str] = Query(default=[]),
    user=Depends(get_current_user),
):  # fmt: skip
    flt: dict = {}
    if q.strip():
        rx = re.escape(q.strip())
        flt["$or"] = [{"name": {"$regex": rx, "$options": "i"}}, {"company_code": {"$regex": rx, "$options": "i"}}]
    if status:
        flt["status"] = {"$in": ["Active" if s == "Active" else s for s in status]}
        if "Active" in status:
            flt["status"] = {"$in": [*status, None]}
    if state:
        flt["$and"] = [{"$or": [{"state": {"$in": state}}, {"address.state": {"$in": state}}]}]
    cos = await db.companies.find(flt, {"_id": 0}).sort("created_at", 1).to_list(None)
    with cs.platform(P):
        staff = await _by_company("users", {"is_active": True}, {"n": {"$sum": 1}, "last": {"$max": "$last_login_at"}})
        pend = await _by_company("staff_requests", {"status": "pending"}, {"n": {"$sum": 1}})
        size = await _by_company("files", {}, {"n": {"$sum": "$size"}})
        owners = {u["id"]: u for u in await db.users.find(
            {"id": {"$in": [c.get("owner_user_id") for c in cos if c.get("owner_user_id")]}},
            {"_id": 0, "id": 1, "name": 1, "pin_phone": 1, "phone": 1, "verified_email": 1, "email": 1}).to_list(None)}  # fmt: skip
        if cs.HOME["id"]:
            from services import first_launch

            em = (first_launch.owner_email() or "").lower()
            home_owner = await db.users.find_one({"company_id": cs.HOME["id"], "email": em}, {"_id": 0}) if em else None
    items = []
    for c in cos:
        o = owners.get(c.get("owner_user_id")) or (home_owner if c["id"] == cs.HOME["id"] else None) or {}
        items.append({
            "id": c["id"], "name": c.get("name"), "code": c.get("company_code"),
            "state": c.get("state") or (c.get("address") or {}).get("state"), "owner_name": o.get("name"),
            "owner_phone": CS.mask_phone(o.get("pin_phone") or o.get("phone")),
            "owner_email": CS.mask_email(o.get("verified_email") or o.get("email") or ""),
            "created_at": c.get("created_at"), "staff_count": (staff.get(c["id"]) or {}).get("n", 0),
            "pending_requests": (pend.get(c["id"]) or {}).get("n", 0),
            "storage_bytes": (size.get(c["id"]) or {}).get("n", 0) or 0,
            "last_activity": (staff.get(c["id"]) or {}).get("last"), "status": c.get("status") or "Active",
            "suspend_reason": c.get("suspend_reason"), "is_home": c["id"] == cs.HOME["id"],
        })  # fmt: skip
    return {"items": items, "total": len(items)}


async def _company(cid: str) -> dict:
    c = await db.companies.find_one({"id": cid}, {"_id": 0})
    if not c:
        raise ApiError(404, "Company not found", "NOT_FOUND")
    return c


@router.post("/companies/{cid}/suspend")
async def suspend(cid: str, body: ReasonIn, request: Request, user=Depends(get_current_user)):
    c = await _company(cid)
    if cid == cs.HOME["id"]:
        raise ApiError(400, "The home company cannot be suspended", "HOME_COMPANY")  # REQ-1039
    if c.get("status") == "Suspended":
        raise ApiError(409, "Already suspended", "ALREADY")
    await db.companies.update_one({"id": cid}, {"$set": {"status": "Suspended", "suspend_reason": body.reason,
                                                         "suspended_at": now_iso(), "updated_at": now_iso()}})  # fmt: skip
    cs.SUSPENDED.add(cid)
    with cs.use_company(cid, "mc2.suspend"):  # every session of the company ends at once
        await db.users.update_many({"company_id": cid}, {"$inc": {"session_epoch": 1}})
        ids = [u["id"] for u in await db.users.find({"company_id": cid}, {"_id": 0, "id": 1}).to_list(None)]
    await db.refresh_tokens.update_many({"user_id": {"$in": ids}, "revoked": False},
                                        {"$set": {"revoked": True, "revoked_at": now_iso(), "reason": "suspended"}})  # fmt: skip
    await _record(
        user, c, "company.suspend", {"status": "Suspended", "reason": body.reason}, request, {"status": "Active"}
    )
    return {"status": "Suspended"}


@router.post("/companies/{cid}/reactivate")
async def reactivate(cid: str, request: Request, user=Depends(get_current_user)):
    c = await _company(cid)
    if c.get("status") != "Suspended":
        raise ApiError(409, "Not suspended", "ALREADY")
    await db.companies.update_one({"id": cid}, {"$set": {"status": "Active", "updated_at": now_iso()},
                                                "$unset": {"suspend_reason": "", "suspended_at": ""}})  # fmt: skip
    cs.SUSPENDED.discard(cid)
    await _record(user, c, "company.reactivate", {"status": "Active"}, request, {"status": "Suspended"})
    return {"status": "Active"}


@router.post("/companies/{cid}/reset-owner-pin")
async def reset_owner_pin(cid: str, request: Request, user=Depends(get_current_user)):
    c = await _company(cid)
    if not c.get("owner_user_id"):
        raise ApiError(400, "This company's Owner is managed by its own start-up steps", "NO_OWNER")
    with cs.use_company(cid, "mc2.reset_owner_pin"):
        o = await db.users.find_one({"id": c["owner_user_id"]}, {"_id": 0})
        if not o:
            raise ApiError(404, "Owner not found", "NOT_FOUND")
        while S.pin_problem(pin := f"{secrets.randbelow(10**6):06d}", o.get("pin_phone")):
            pass
        await CS.end_sessions_and_set_pin(o["id"], pin, temp=True)
    if o.get("verified_email"):
        await CS.send_email(o["verified_email"], "Your BillPe Owner PIN was reset",
                            f"<p>BillPe support reset the Owner PIN for {c['name']}. Sign in with the temporary PIN "
                            "you were given and set a new one.</p>", "owner_pin_notice")  # fmt: skip
    await _record(user, c, "staff.pin_reset_platform", {"how": "Reset by BillPe platform", "temporary": True}, request)
    return {"temp_pin": pin, "message": "Shown once — give it to the Owner"}


async def _record(user: dict, c: dict, action: str, detail: dict, request: Request, before: dict | None = None) -> None:
    await CS.platform_log(action, c["id"], user, {**detail, "company": c.get("name"), "code": c.get("company_code")})
    with cs.use_company(c["id"], "mc2.platform_history"):  # the row belongs to that company's history
        await write_audit({"id": "platform", "name": "BillPe platform"}, action, "company", c["id"],
                          company_id=c["id"], before=before or {}, after=detail, ip=client_ip(request))  # fmt: skip


@router.get("/log")
async def log(limit: int = 200, user=Depends(get_current_user)):
    rows = await db.platform_log.find({}, {"_id": 0}).sort("at", -1).limit(min(limit, 500)).to_list(None)
    return {"items": rows}
