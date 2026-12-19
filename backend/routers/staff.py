"""B3: staff sign-up / sign-in with company code + phone + PIN, approval, PIN set / reset / change, unlock, company code.
Public routes live under /auth/staff (same IP limit, lockdown and session as email login); the Owner / Super Admin
powers under /staff are special powers checked in code, never a grantable permission."""

import secrets
from typing import Literal

from fastapi import APIRouter, Depends, Request, Response
from pydantic import Field
from pymongo.errors import DuplicateKeyError

from core import company_scope as cs
from db import db
from deps import create_access_token, enforce_rate_limit, get_current_user
from routers.auth import RT_COOKIE, _hash_token, _login_event, _mfa_policy_requires, _token_response, ahash_password
from services import emergency_lock as EL
from services import staff_auth as S
from utils import ApiError, StrictModel, base_doc, client_ip, new_id, now_iso, write_audit

auth_router = APIRouter(prefix="/auth/staff", tags=["auth"])
router = APIRouter(prefix="/staff", tags=["staff"])
REQ_PROJ = {"_id": 0, "pin_hash": 0}


def _mask(phone: str | None) -> str:
    return f"{phone[:2]}••••••{phone[-2:]}" if phone else "—"


async def _code_company(code: str) -> dict:
    c = await S.company_by_code(code)
    if not c:
        raise ApiError(404, S.NO_CODE, "NO_SUCH_COMPANY_CODE")
    return c


# ---------------- public: lookup, request, sign-in ----------------
@auth_router.get("/company")
async def company_for_code(code: str, request: Request):
    """REQ-940: "You are joining <Company name>"."""
    await enforce_rate_limit(f"public:staffcode:{client_ip(request)}", 30, 60)
    c = await _code_company(code)
    return {"company_name": c["name"], "code": c["company_code"]}


class RequestIn(StrictModel):
    code: str = Field(max_length=12)
    name: str = Field(min_length=2, max_length=80)
    phone: str = Field(max_length=20)
    pin: str = Field(max_length=6)
    confirm_pin: str = Field(max_length=6)


@auth_router.post("/request", status_code=201)
async def request_access(body: RequestIn, request: Request):
    ip = client_ip(request)
    try:
        await enforce_rate_limit(f"public:staffreq:{ip}", 5, 3600)  # REQ-949
    except ApiError:
        raise ApiError(429, S.TOO_MANY, "RATE_LIMITED")
    c = await _code_company(body.code)
    phone = S.norm_phone(body.phone)
    if not phone:
        raise ApiError(422, "Enter a 10-digit mobile number", "BAD_PHONE")
    S.check_pin(body.pin, phone)
    await EL.refuse_lock_pin(c["id"] if c else None, body.pin)  # EL1 REQ-1372
    if body.pin != body.confirm_pin:
        raise ApiError(422, "PINs do not match", "PIN_MISMATCH")
    cid = c["id"]
    if await db.users.find_one({"company_id": cid, "$or": [{"phone": phone}, {"pin_phone": phone}]}, {"_id": 1}):
        raise ApiError(409, "This phone already has a login here. Sign in instead.", "PHONE_HAS_LOGIN")
    if await db.staff_requests.find_one({"company_id": cid, "phone": phone, "status": "pending"}, {"_id": 1}):
        raise ApiError(409, "Your request is already waiting for approval", "REQUEST_PENDING")
    if await db.staff_requests.count_documents({"company_id": cid, "status": "pending"}) >= S.PENDING_CAP:
        raise ApiError(429, S.TOO_MANY, "RATE_LIMITED")
    doc = {"id": new_id(), "company_id": cid, "user_id": new_id(), "name": body.name.strip(), "phone": phone,
           "pin_hash": await S.ahash_pin(body.pin), "status": "pending", "ip": ip,
           "user_agent": request.headers.get("user-agent", "")[:300], "created_at": now_iso()}  # fmt: skip
    try:
        await db.staff_requests.insert_one(dict(doc))
    except DuplicateKeyError:
        raise ApiError(409, "Your request is already waiting for approval", "REQUEST_PENDING")
    who = {"id": doc["user_id"], "name": doc["name"], "company_id": cid}
    await write_audit(who, "staff.request", "staff_request", doc["id"], after={"name": doc["name"], "phone": phone,
                      "status": "Pending"}, ip=ip, company_id=cid)  # fmt: skip
    from services.notify import notify_users

    await notify_users(cid, await S.approver_ids(cid), "Staff request", f"{doc['name']} ({_mask(phone)}) asked to join",
                       "staff_request", "staff_request", doc["id"], "/users?tab=requests")  # fmt: skip
    return {"status": "pending", "company_name": c["name"],
            "message": f"Request sent to {c['name']}. You can sign in once your Owner or Super Admin approves it."}  # fmt: skip


class PinLoginIn(StrictModel):
    code: str = Field(max_length=12)
    phone: str = Field(max_length=20)
    pin: str = Field(max_length=12)


async def _fail(request: Request, ident: str, reason: str, user_id: str | None = None, status=401, msg=S.WRONG):
    await _login_event(ident, False, request, reason, user_id)
    raise ApiError(
        status, msg, "INVALID_CREDENTIALS" if status == 401 else "PIN_LOCKED" if status == 423 else "SIGN_IN_REFUSED"
    )


@auth_router.post("/login")
async def pin_login(body: PinLoginIn, request: Request, response: Response):
    # EL1: a wrong PIN (401) or a locked PIN (423) is also an EL try (REQ-1373/1378/1379) — a comment, not in OpenAPI
    await enforce_rate_limit(f"login:{client_ip(request)}", 10, 60)  # the same IP limit as email login
    found: dict = {}
    try:
        return await _pin_login(body, request, response, found)
    except ApiError as e:
        if e.code not in ("INVALID_CREDENTIALS", "PIN_LOCKED"):
            raise
        user, c, ip = found.get("user"), found.get("company"), client_ip(request)
        hidden = not user or len(body.pin) == 10
        cid = (
            (user or {}).get("company_id")
            or (c or {}).get("id")
            or (await EL.home() if not body.code.strip() else None)
        )
        got = await EL.attempt(cid, body.pin, ip, ip, hidden, "website sign-in")
        if got and user and not hidden:  # REQ: the one wrong-PIN count of a correct EL code is undone
            await db.users.update_one({"id": user["id"], "pin_failed": {"$gt": 0}}, {"$inc": {"pin_failed": -1}})
        if got == "locked":
            raise ApiError(*EL.LOCKED) from None
        if got == "unlocked":
            return {"unlocked": True}
        raise


async def _pin_login(body: PinLoginIn, request: Request, response: Response, found: dict):
    phone = S.norm_phone(body.phone)
    ident = S.login_id(body.code, phone)
    c = await S.company_by_code(body.code)
    user = c and phone and await db.users.find_one({"company_id": c["id"], "pin_phone": phone}, {"_id": 0})
    found.update(user=user or None, company=c or None)
    from services import first_launch
    from services.owner_bootstrap import demo_login_allowed

    if first_launch.login_refused((user or {}).get("email") or ""):
        await _login_event(ident, False, request, "first_launch_lockdown", (user or {}).get("id"))
        raise ApiError(403, first_launch.REFUSED, "SETUP_IN_PROGRESS")
    if not user:
        req = c and phone and await db.staff_requests.find_one(
            {"company_id": c["id"], "phone": phone, "status": {"$in": ["pending", "rejected"]}}, {"_id": 0},
            sort=[("created_at", -1)])  # fmt: skip
        if req and await S.averify_pin(body.pin, req.get("pin_hash")):
            if req["status"] == "pending":
                await _fail(request, ident, "pin_pending", status=403,
                            msg="Waiting for approval by your Owner or Super Admin")  # fmt: skip
            await _fail(request, ident, "pin_rejected", status=403,
                        msg=f"Your request was not approved: {req.get('reason') or '—'}")  # fmt: skip
        if not req:
            await S.averify_pin(body.pin, None)
        await _fail(request, ident, "pin_unknown")
    if not user.get("is_active"):  # REQ-956: exactly as email login answers a deactivated account
        await S.averify_pin(body.pin, None)
        await _fail(request, ident, "pin_inactive", user["id"])
    if user.get("is_demo") and not demo_login_allowed(request):
        await _fail(request, ident, "demo_disabled", user["id"], 401, "Demo accounts are not available on this host")
    got = await S.pin_check(user, body.pin, client_ip(request), {"last_login_at": now_iso()})
    if got != "ok":
        await _fail(request, ident, got, user["id"], *((423, S.LOCKED) if got.startswith("pin_locked") else ()))
    if user.get("pin_temp"):  # REQ-957: nothing opens until a new PIN is set
        await _login_event(ident, True, request, "pin_temp_ok", user["id"])
        return {"pin_change_required": True, "pin_token": create_access_token(user, "pin_change", 10),
                "user": {"name": user["name"]}}  # fmt: skip
    if user.get("mfa_enabled"):  # MFA untouched: the same second step as email login
        await _login_event(ident, True, request, "pin_ok_mfa_pending", user["id"])
        return {"mfa_required": True, "mfa_token": create_access_token(user, "mfa", 5),
                "user": {"name": user["name"], "email": user["email"]}}  # fmt: skip
    await _login_event(ident, True, request, "ok_pin", user["id"])
    out = await _token_response(user, request, response)
    out["mfa_setup_required"] = await _mfa_policy_requires(user)
    return out


class FirstPinIn(StrictModel):
    pin_token: str
    new_pin: str = Field(max_length=6)
    confirm_pin: str = Field(max_length=6)


@auth_router.post("/first-pin")
async def first_pin(body: FirstPinIn, request: Request, response: Response):
    import jwt

    from deps import JWT_ALG, JWT_SECRET

    try:
        payload = jwt.decode(body.pin_token, JWT_SECRET, algorithms=[JWT_ALG], audience="erp")
        assert payload.get("type") == "pin_change"
    except Exception:  # noqa: BLE001
        raise ApiError(401, "This step expired — sign in again", "INVALID_TOKEN")
    cs.set_company(payload.get("cid"))  # MC2-r1: the first-PIN step runs as the token's company (like the MFA step)
    user = await db.users.find_one({"id": payload["sub"], "is_active": True}, {"_id": 0})
    if not user or not user.get("pin_temp"):
        raise ApiError(401, "This step expired — sign in again", "INVALID_TOKEN")
    S.check_pin(body.new_pin, user.get("pin_phone"))
    await EL.refuse_lock_pin(user.get("company_id"), body.new_pin)  # EL1 REQ-1372
    if body.new_pin != body.confirm_pin:
        raise ApiError(422, "PINs do not match", "PIN_MISMATCH")
    if await S.averify_pin(body.new_pin, user.get("pin_hash")):
        raise ApiError(422, "Choose a PIN different from the temporary one", "PIN_REUSED")
    await _save_pin(user["id"], body.new_pin, temp=False)
    await write_audit(user, "staff.pin_change", "user", user["id"], after={"pin": "changed"}, ip=client_ip(request))
    user = await db.users.find_one({"id": user["id"]}, {"_id": 0})
    if user.get("mfa_enabled"):
        return {"mfa_required": True, "mfa_token": create_access_token(user, "mfa", 5),
                "user": {"name": user["name"], "email": user["email"]}}  # fmt: skip
    c = await db.companies.find_one({"id": user["company_id"]}, {"_id": 0, "company_code": 1})
    await _login_event(S.login_id((c or {}).get("company_code") or "", user.get("pin_phone")), True, request,
                       "ok_pin", user["id"])  # fmt: skip
    out = await _token_response(user, request, response)
    out["mfa_setup_required"] = await _mfa_policy_requires(user)
    return out


async def _save_pin(user_id: str, pin: str, temp: bool, phone: str | None = None, keep_rt: str | None = None):
    upd = {"pin_hash": await S.ahash_pin(pin), "pin_temp": temp, "pin_failed": 0, "pin_locked_until": None,
           "pin_changed_at": now_iso(), "updated_at": now_iso()}  # fmt: skip
    if phone:
        upd["pin_phone"] = phone
    await db.users.update_one({"id": user_id}, {"$set": upd, "$inc": {"session_epoch": 1}})  # old access tokens die now
    q = {"user_id": user_id, "revoked": False, **({"token_hash": {"$ne": _hash_token(keep_rt)}} if keep_rt else {})}
    await db.refresh_tokens.update_many(q, {"$set": {"revoked": True, "revoked_at": now_iso(), "reason": "pin_change"}})


class ChangePinIn(StrictModel):
    current_pin: str = Field(max_length=6)
    new_pin: str = Field(max_length=6)
    confirm_pin: str = Field(max_length=6)


@auth_router.post("/change-pin")
async def change_pin(body: ChangePinIn, request: Request, user: dict = Depends(get_current_user)):
    """REQ-967: own PIN; the other sessions end, this one stays."""
    await enforce_rate_limit(f"login:{client_ip(request)}", 10, 60)
    full = await db.users.find_one({"id": user["id"]}, {"_id": 0, "pin_hash": 1, "pin_phone": 1})
    if not full.get("pin_hash"):
        raise ApiError(409, "You have no PIN yet — ask your Owner or Super Admin to set one", "NO_PIN")
    if not await S.averify_pin(body.current_pin, full["pin_hash"]):
        raise ApiError(400, "Current PIN is wrong", "INVALID_CREDENTIALS")
    S.check_pin(body.new_pin, full.get("pin_phone"))
    await EL.refuse_lock_pin(full.get("company_id"), body.new_pin)  # EL1 REQ-1372
    if body.new_pin != body.confirm_pin:
        raise ApiError(422, "PINs do not match", "PIN_MISMATCH")
    await _save_pin(user["id"], body.new_pin, temp=False, keep_rt=request.cookies.get(RT_COOKIE))
    await write_audit(user, "staff.pin_change", "user", user["id"], after={"pin": "changed"}, ip=client_ip(request))
    fresh = await db.users.find_one({"id": user["id"]}, {"_id": 0, "id": 1, "company_id": 1, "session_epoch": 1})
    return {"ok": True, "access_token": create_access_token(fresh)}  # this session goes on; every other one ends


@auth_router.get("/me")
async def my_pin(user: dict = Depends(get_current_user)):
    full = await db.users.find_one({"id": user["id"]}, {"_id": 0, "pin_hash": 1, "pin_phone": 1})
    return {"has_pin": bool(full.get("pin_hash")), "phone": full.get("pin_phone")}


# ---------------- Owner / Super Admin powers ----------------
def _power(what: str):
    async def owner_or_super_admin(user: dict = Depends(get_current_user)) -> dict:
        S.require_power(user, what)
        return user

    return owner_or_super_admin


POWER = _power("this")


@router.get("/company-code")
async def get_code(user: dict = Depends(POWER)):
    c = await db.companies.find_one({"id": user["company_id"]}, {"_id": 0, "name": 1, "company_code": 1})
    code = c.get("company_code")
    return {"company_name": c["name"], "prefix": S.code_prefix(c["name"]), "code": code,
            "digits": code[2:] if code else None, "is_set": bool(code)}  # fmt: skip


async def _code_for(user: dict, digits: str) -> tuple[str, bool]:
    if not (len(digits) == 4 and digits.isdigit()):
        raise ApiError(422, "Enter 4 digits", "BAD_CODE")
    c = await db.companies.find_one({"id": user["company_id"]}, {"_id": 0, "name": 1})
    code = S.code_prefix(c["name"]) + digits
    other = await db.companies.find_one({"company_code": code, "id": {"$ne": user["company_id"]}}, {"_id": 1})
    return code, not other


@router.get("/company-code/check")
async def check_code(digits: str, user: dict = Depends(POWER)):
    code, free = await _code_for(user, digits)
    return {"code": code, "available": free}


class CodeIn(StrictModel):
    digits: str = Field(max_length=4)
    confirm: bool = False


@router.put("/company-code")
async def set_code(body: CodeIn, request: Request, user: dict = Depends(POWER)):
    code, free = await _code_for(user, body.digits)
    if not free:
        raise ApiError(409, "Already taken — try other digits", "CODE_TAKEN")
    before = await db.companies.find_one({"id": user["company_id"]}, {"_id": 0, "company_code": 1})
    old = before.get("company_code")
    if old == code:
        return {"code": code, "changed": False}
    if old and not body.confirm:  # REQ-936
        raise ApiError(
            409, "Staff will need the new code to sign in. The old code stops working now.", "CONFIRM_CODE_CHANGE"
        )
    try:
        await db.companies.update_one(
            {"id": user["company_id"]}, {"$set": {"company_code": code, "updated_at": now_iso()}}
        )
    except DuplicateKeyError:
        raise ApiError(409, "Already taken — try other digits", "CODE_TAKEN")
    await write_audit(user, "company.code_change" if old else "company.code_set", "company", user["company_id"],
                      before={"company_code": old}, after={"company_code": code}, ip=client_ip(request))  # fmt: skip
    return {"code": code, "changed": True}


@router.get("/requests")
async def list_requests(
    status: Literal["pending", "approved", "rejected", "all"] = "pending", user: dict = Depends(POWER)
):
    q = {"company_id": user["company_id"], **({} if status == "all" else {"status": status})}
    items = await db.staff_requests.find(q, REQ_PROJ).sort("created_at", -1).limit(200).to_list(200)
    pending = await db.staff_requests.count_documents({"company_id": user["company_id"], "status": "pending"})
    return {"items": items, "pending": pending}


async def _decide(user: dict, req_id: str, upd: dict, unset: dict | None = None) -> dict:
    """Q-182: one atomic pending → decided transition; the loser reads who won."""
    upd |= {"decided_by": user["id"], "decided_by_name": user.get("name"), "decided_at": now_iso()}
    won = await db.staff_requests.find_one_and_update(
        {"id": req_id, "company_id": user["company_id"], "status": "pending"},
        {"$set": upd, **({"$unset": unset} if unset else {})},
        projection={"_id": 0},
    )  # returns the document as it was (with the PIN hash) to the single winner
    if won:
        return won
    seen = await db.staff_requests.find_one({"id": req_id, "company_id": user["company_id"]}, {"_id": 0})
    if not seen:
        raise ApiError(404, "Request not found", "NOT_FOUND")
    raise ApiError(409, f"Already decided by {seen.get('decided_by_name') or 'someone else'}", "ALREADY_DECIDED")


class ApproveIn(StrictModel):
    role_id: str = Field(min_length=1)
    project_scope: list[str] = ["*"]


@router.post("/requests/{req_id}/approve")
async def approve(req_id: str, body: ApproveIn, request: Request, user: dict = Depends(POWER)):
    role = await db.roles.find_one({"id": body.role_id, "company_id": user["company_id"], "is_active": True},
                                   {"_id": 0, "id": 1, "name": 1})  # fmt: skip
    if not role:
        raise ApiError(400, "Choose a role", "INVALID_ROLE")
    from services import access_guard

    await access_guard.guard_grants(user, [], [role["id"]])
    req = await _decide(user, req_id, {"status": "approved", "role_id": role["id"]}, {"pin_hash": ""})
    cid = user["company_id"]
    doc = {**base_doc(user, cid), "id": req["user_id"], "name": req["name"], "email": S.staff_email(req["phone"], cid),
           "phone": req["phone"], "pin_phone": req["phone"], "pin_hash": req["pin_hash"], "pin_temp": False,
           "role_id": role["id"], "role_ids": [role["id"]], "project_scope": body.project_scope or ["*"],
           "password_hash": await ahash_password(secrets.token_urlsafe(32)), "must_change_password": False,
           "mfa_enabled": False, "password_history": [], "failed_attempts": 0, "locked_until": None,
           "login_kind": "phone", "staff_request_id": req["id"]}  # fmt: skip
    try:
        await db.users.insert_one(doc)
    except DuplicateKeyError:
        await db.staff_requests.update_one({"id": req_id}, {"$set": {"status": "pending", "pin_hash": req["pin_hash"]},
                                           "$unset": {"decided_by": "", "decided_by_name": "", "decided_at": "", "role_id": ""}})  # fmt: skip
        raise ApiError(409, "This phone already has a login here.", "PHONE_HAS_LOGIN")
    await write_audit(user, "staff.approve", "user", doc["id"], after={"name": doc["name"], "phone": doc["phone"],
                      "role_id": role["id"], "status": "Approved"}, ip=client_ip(request))  # fmt: skip
    return {"ok": True, "user_id": doc["id"], "role_name": role["name"]}


class RejectIn(StrictModel):
    reason: str = Field(min_length=3, max_length=200)


@router.post("/requests/{req_id}/reject")
async def reject(req_id: str, body: RejectIn, request: Request, user: dict = Depends(POWER)):
    req = await _decide(user, req_id, {"status": "rejected", "reason": body.reason.strip()})
    await write_audit(user, "staff.reject", "staff_request", req_id, after={"name": req["name"], "phone": req["phone"],
                      "reason": body.reason.strip(), "status": "Rejected"}, ip=client_ip(request))  # fmt: skip
    return {"ok": True}


@router.get("/pin-status")
async def pin_status(user: dict = Depends(POWER)):
    rows = db.users.find({"company_id": user["company_id"]},
                         {"_id": 0, "id": 1, "pin_hash": 1, "pin_temp": 1, "pin_locked_until": 1, "pin_phone": 1})  # fmt: skip
    return {"items": {u["id"]: {"has_pin": bool(u.get("pin_hash")), "temporary": bool(u.get("pin_temp")),
                                "locked": S.is_locked(u), "phone": u.get("pin_phone")} async for u in rows}}  # fmt: skip


class SetPinIn(StrictModel):
    pin: str | None = Field(default=None, max_length=6)
    generate: bool = False


def _generate(phone: str | None) -> str:
    while S.pin_problem(pin := f"{secrets.randbelow(10**6):06d}", phone):
        pass
    return pin


@router.post("/users/{user_id}/pin")
async def set_pin(user_id: str, body: SetPinIn, request: Request, user: dict = Depends(_power("Set PIN"))):
    target = await db.users.find_one({"id": user_id, "company_id": user["company_id"]}, {"_id": 0})
    if not target:
        raise ApiError(404, "User not found", "NOT_FOUND")
    await S.guard_pin_target(user, target)
    phone = S.norm_phone(target.get("pin_phone") or target.get("phone"))
    if not phone:
        raise ApiError(409, "Add a 10-digit mobile number to this user first", "NO_PHONE")
    if await db.users.find_one({"company_id": user["company_id"], "id": {"$ne": user_id},
                                "$or": [{"pin_phone": phone}, {"phone": phone}]}, {"_id": 1}):  # fmt: skip
        raise ApiError(409, "Another login here already uses this phone", "PHONE_HAS_LOGIN")
    pin = _generate(phone) if body.generate else S.check_pin(body.pin or "", phone)
    while body.generate and await EL.equals_lock(user["company_id"], pin):  # EL1: never hand out the lock code
        pin = _generate(phone)
    if not body.generate:
        await EL.refuse_lock_pin(user["company_id"], pin)  # EL1 REQ-1372
    own = user_id == user["id"]
    had = bool(target.get("pin_hash"))
    try:
        await _save_pin(
            user_id, pin, temp=not own, phone=phone, keep_rt=request.cookies.get(RT_COOKIE) if own else None
        )
    except DuplicateKeyError:
        raise ApiError(409, "Another login here already uses this phone", "PHONE_HAS_LOGIN")
    await write_audit(user, "staff.pin_reset" if had else "staff.pin_set", "user", user_id,
                      after={"pin": "reset" if had else "set", "temporary": not own}, ip=client_ip(request))  # fmt: skip
    # REQ-963: a generated PIN is shown exactly once, in this response only (never stored, logged or audited)
    return {"ok": True, "temporary": not own, **({"pin": pin} if body.generate else {})}


@router.post("/users/{user_id}/unlock")
async def unlock(user_id: str, request: Request, user: dict = Depends(_power("Unlock"))):
    target = await db.users.find_one({"id": user_id, "company_id": user["company_id"]}, {"_id": 0, "id": 1})
    if not target:
        raise ApiError(404, "User not found", "NOT_FOUND")
    await db.users.update_one({"id": user_id}, {"$set": {"pin_locked_until": None, "pin_failed": 0}})
    await write_audit(user, "staff.unlock", "user", user_id, after={"locked": "No"}, ip=client_ip(request))
    return {"ok": True}
