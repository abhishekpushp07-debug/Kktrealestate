"""Phase OA1: the owner app's link routes (/api/owner-app/v1: link, unlink, lock-state, me) and the Owner's website list
(/api/owner-app/admin). Home company (KKT) only: any other company gets 404 (REQ-1149). catalog/reports/health come in
OA2 and answer 404 until then."""

from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from pydantic import Field

from core import company_scope as cs
from core.errors import ApiError
from db import db
from deps import _current_roles_version, enforce_rate_limit, get_current_user
from services import owner_app as O
from services import rbac
from services import staff_auth as S
from utils import StrictModel, client_ip, now_iso

router = APIRouter(prefix="/owner-app/v1", tags=["owner-app"])
admin = APIRouter(prefix="/owner-app/admin", tags=["owner-app"])
WRONG = (401, S.WRONG, "INVALID_CREDENTIALS")  # B3's one generic refusal (REQ-1134/1135)
REVOKED = (401, "This phone is not linked", "LINK_REVOKED")
NOT_FOUND = (404, "Not found", "NOT_FOUND")
NO_STORE = {"Cache-Control": "no-store"}


async def _home() -> str:
    from services.company_home import home_company_id

    home = await home_company_id()
    cs.set_company(home)
    return home


def _bearer(request: Request) -> str:
    h = request.headers.get("authorization") or ""
    return h[7:].strip() if h.lower().startswith("bearer ") else ""


def _not_home_session(token: str, home: str) -> bool:
    """A website session of another company calling an owner-app route → 404, like every other route for it."""
    import jwt

    from deps import JWT_ALG, JWT_SECRET

    try:
        cid = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALG], audience="erp").get("cid")
    except Exception:
        return False
    return bool(cid) and cid != home


async def access_of(user: dict) -> dict:
    return await rbac.resolve(user, await _current_roles_version(fresh=True), now_iso())


def role_of(user: dict, eff: dict) -> str:
    return "Owner" if S.is_owner(user) else ((eff.get("role_names") or ["Staff"])[0] or "Staff")


async def device(request: Request) -> tuple[dict, dict]:
    """REQ-1141…1143: a valid device key of a linked phone whose person is active, still has the permission and whose
    company is not suspended; otherwise that key ends at once and every call answers 401 LINK_REVOKED (Q-237)."""
    home, key = await _home(), _bearer(request)
    link = key and await db.owner_app_links.find_one(
        {"company_id": home, "key_hash": O.sha(key), "status": "linked"}, {"_id": 0}
    )
    if not link:
        if key and _not_home_session(key, home):
            raise ApiError(*NOT_FOUND)
        raise ApiError(*REVOKED)
    user = await db.users.find_one(
        {"id": link["user_id"], "company_id": home}, {"_id": 0, "pin_hash": 0, "password_hash": 0}
    )
    co = await db.companies.find_one({"id": home}, {"_id": 0, "status": 1, "name": 1, "company_code": 1})
    why = ("suspended" if (co or {}).get("status") == "Suspended" or home in cs.SUSPENDED
           else "deactivated" if not user or not user.get("is_active")
           else "no_permission" if O.PERM not in (eff := await access_of(user))["permissions"] else None)  # fmt: skip
    if why:
        await O.end(link, why, None, "ownerapp.key_refused", client_ip(request), reason=O.ENDED[why])
        raise ApiError(*REVOKED)
    seen = link.get("last_seen_at")
    if not seen or datetime.fromisoformat(seen) < datetime.now(UTC) - timedelta(seconds=60):
        await db.owner_app_links.update_one({"id": link["id"]}, {"$set": {"last_seen_at": now_iso()}})
    return link, user | {"company": co or {}, "role_label": role_of(user, eff)}


class LinkIn(StrictModel):
    company_code: str = Field(max_length=12)
    phone: str = Field(max_length=20)
    pin: str = Field(max_length=12)
    device_id: str = Field(min_length=8, max_length=128)
    device_name: str = Field(min_length=1, max_length=60)


async def _ip_limit(request: Request):
    try:
        await enforce_rate_limit(f"ownerapp-link:{client_ip(request)}", 10, 60)  # REQ-1151
    except ApiError as e:
        retry = str((e.extra or {}).get("retry_after") or 60)
        return JSONResponse({"detail": "Too many link requests — try again shortly", "code": "SLOW_DOWN"}, 429,
                            headers={"Retry-After": retry, **NO_STORE})  # fmt: skip
    return None


@router.post("/link")
async def ask_link(body: LinkIn, request: Request):
    """REQ-1133…1135, 1145: company code + phone + the person's own B3 PIN → a pending request and a one-time poll
    secret. Every wrong part answers the same refusal and counts under the B3 lockout."""
    if slow := await _ip_limit(request):
        return slow
    home, ip = await _home(), client_ip(request)
    c = await S.company_by_code(body.company_code)
    if c and c["id"] != home:
        raise ApiError(*NOT_FOUND)
    phone = S.norm_phone(body.phone)
    user = c and phone and await db.users.find_one({"company_id": home, "pin_phone": phone}, {"_id": 0})
    if not user or not user.get("is_active") or user.get("pin_temp") or not user.get("pin_hash"):
        S.verify_pin(body.pin, None)  # the same work as a real check, so the answer time says nothing
        raise ApiError(*WRONG)
    probe = {"id": "-", "person": user.get("name") or "", "device_name": body.device_name,
             "device_id": body.device_id, "company_id": home, "user_id": user["id"]}  # fmt: skip
    got = await S.pin_check(user, body.pin, ip)
    if got != "ok":
        await O.history(
            None, "ownerapp.link_refused", probe, ip, reason="locked" if got.startswith("pin_locked") else "wrong PIN"
        )
        raise ApiError(423, S.LOCKED, "PIN_LOCKED") if got.startswith("pin_locked") else ApiError(*WRONG)
    eff = await access_of(user)
    if O.PERM not in eff["permissions"]:
        await O.history(None, "ownerapp.link_refused", probe, ip, reason="no Owner app access")
        raise ApiError(*WRONG)
    await O.expire_old(home, user["id"])
    mine = {"company_id": home, "user_id": user["id"]}
    if await db.owner_app_links.count_documents(mine | {"status": "pending"}) >= O.MAX_PENDING:
        raise ApiError(409, "You already have 3 phones waiting for the Owner's approval", "TOO_MANY_PENDING")
    if await db.owner_app_links.count_documents(mine | {"status": {"$in": list(O.LIVE)}}) >= O.MAX_LINKED:
        raise ApiError(409, "You already have 3 linked phones — unlink one first", "TOO_MANY_LINKED")
    poll = O.new_secret()
    link = O.new_link(c, user, role_of(user, eff), body.device_id, body.device_name.strip(), poll, ip)
    await db.owner_app_links.insert_one(dict(link))
    await O.history(None, "ownerapp.link_asked", link, ip)
    return JSONResponse({"state": "pending", "poll_secret": poll, "message": "Waiting for the Owner to approve this phone on the website"},
                        headers=NO_STORE)  # fmt: skip


@router.get("/link")
async def poll_link(request: Request):
    """REQ-1136…1138: poll with `Authorization: Bearer <poll secret>`. The first poll after approval gets the device key,
    once; it is made then, so only its hash is ever stored."""
    home, poll = await _home(), _bearer(request)
    link = poll and await db.owner_app_links.find_one({"company_id": home, "poll_hash": O.sha(poll)}, {"_id": 0})
    if not link:
        if poll and _not_home_session(poll, home):
            raise ApiError(*NOT_FOUND)
        raise ApiError(*REVOKED)
    if link["status"] == "pending":
        if O.expired(link):
            await O.end(link, "expired", None, "ownerapp.expired")
            raise ApiError(*REVOKED)
        raise ApiError(401, "Waiting for the Owner to approve this phone", "LINK_PENDING")
    if link["status"] == "approved":
        key = O.new_secret()
        r = await db.owner_app_links.update_one(
            {"id": link["id"], "status": "approved"},
            {"$set": {"status": "linked", "key_hash": O.sha(key), "linked_at": now_iso()}},
        )
        if r.modified_count:
            return JSONResponse(
                {"state": "approved", "token": key, "message": "This phone is linked"}, headers=NO_STORE
            )
        link["status"] = "linked"
    if link["status"] == "linked":
        return JSONResponse({"state": "approved", "message": "This phone already has its key"}, headers=NO_STORE)
    raise ApiError(*REVOKED)


@router.post("/unlink")
async def unlink(request: Request, d=Depends(device)):
    link, user = d
    await O.end(link, "unlinked", user, "ownerapp.unlinked", client_ip(request))  # REQ-1141
    return {"ok": True}


@router.get("/lock-state")
async def lock_state(d=Depends(device)):
    return {"locked": False}  # REQ-1144: until EL is built


@router.get("/me")
async def me(d=Depends(device)):
    _, user = d
    co = user["company"]
    return {
        "name": user.get("name"),
        "role": user["role_label"],
        "company": {"name": co.get("name"), "code": co.get("company_code")},
    }


# ---------- the Owner's website list (Settings → Owner app) ----------
async def boss(user: dict = Depends(get_current_user)) -> dict:
    if user.get("company_id") != await _home():
        raise ApiError(*NOT_FOUND)
    if not (S.is_owner(user) or S.is_super(user)):
        raise ApiError(403, "Only the Owner or a Super Admin can open this", "OWNER_OR_SUPER_ADMIN_ONLY")
    return user


async def owner(user: dict = Depends(get_current_user)) -> dict:
    user = await boss(user)
    if not S.is_owner(user):  # REQ-1147: Super Admin reads only
        raise ApiError(403, "Only the Owner can do this", "OWNER_ONLY")
    return user


async def _get(lid: str, home: str, states) -> dict:
    link = await db.owner_app_links.find_one({"id": lid, "company_id": home}, {"_id": 0})
    if not link:
        raise ApiError(404, "Link not found", "NOT_FOUND")
    if link["status"] not in states:
        raise ApiError(409, "This phone's link has already changed — refresh the list", "LINK_CHANGED")
    return link


@admin.get("/links")
async def links(user: dict = Depends(boss)):
    home = await _home()
    await O.expire_old(home)
    rows = (
        await db.owner_app_links.find({"company_id": home, "status": {"$in": ["pending", *O.LIVE]}}, {"_id": 0})
        .sort("asked_at", -1)
        .to_list(200)
    )
    return {"pending": [O.row(r) for r in rows if r["status"] == "pending"],
            "linked": [O.row(r) for r in rows if r["status"] in O.LIVE], "can_act": S.is_owner(user)}  # fmt: skip


@admin.post("/links/{lid}/approve")
async def approve(lid: str, request: Request, user: dict = Depends(owner)):
    home, ip = await _home(), client_ip(request)
    link = await _get(lid, home, ("pending",))
    if O.expired(link):
        await O.end(link, "expired", None, "ownerapp.expired")
        raise ApiError(409, "This request is more than 24 hours old and has expired", "LINK_EXPIRED")
    live = {"company_id": home, "user_id": link["user_id"], "status": {"$in": list(O.LIVE)}}
    if await db.owner_app_links.count_documents(live) >= O.MAX_LINKED:
        raise ApiError(409, f"{link['person']} already has 3 linked phones — revoke one first", "TOO_MANY_LINKED")
    r = await db.owner_app_links.update_one({"id": lid, "status": "pending"},
                                            {"$set": {"status": "approved", "approved_at": now_iso(), "approved_by": user["id"]}})  # fmt: skip
    if not r.modified_count:
        raise ApiError(409, "This phone's link has already changed — refresh the list", "LINK_CHANGED")
    async for old in db.owner_app_links.find({"company_id": home, "device_id": link["device_id"], "id": {"$ne": lid},
                                              "status": {"$in": list(O.LIVE)}}, {"_id": 0}):  # fmt: skip
        await O.end(
            old, "replaced", user, "ownerapp.replaced", ip, by=link["person"]
        )  # REQ-1146: one phone, one person
    await O.history(user, "ownerapp.approved", link, ip)
    return O.row({**link, "status": "approved"})


@admin.post("/links/{lid}/reject")
async def reject(lid: str, request: Request, user: dict = Depends(owner)):
    link = await _get(lid, await _home(), ("pending",))
    if not await O.end(link, "rejected", user, "ownerapp.rejected", client_ip(request)):
        raise ApiError(409, "This phone's link has already changed — refresh the list", "LINK_CHANGED")
    return {"ok": True}


@admin.post("/links/{lid}/revoke")
async def revoke(lid: str, request: Request, user: dict = Depends(owner)):
    link = await _get(lid, await _home(), O.LIVE)
    if not await O.end(link, "revoked", user, "ownerapp.revoked", client_ip(request)):
        raise ApiError(409, "This phone's link has already changed — refresh the list", "LINK_CHANGED")
    return {"ok": True}


class RenameIn(StrictModel):
    device_name: str = Field(min_length=1, max_length=60)


@admin.patch("/links/{lid}")
async def rename(lid: str, body: RenameIn, request: Request, user: dict = Depends(owner)):
    link = await _get(lid, await _home(), ("pending", *O.LIVE))
    name = body.device_name.strip()
    await db.owner_app_links.update_one({"id": lid}, {"$set": {"device_name": name}})
    await O.history(user, "ownerapp.renamed", link, client_ip(request), renamed_to=name)
    return O.row({**link, "device_name": name})
