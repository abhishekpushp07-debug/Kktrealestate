"""B3 (REQ-931…972): company code, staff phone + PIN rules, Owner / Super Admin special powers. Leaf service."""

import asyncio
import re
from datetime import UTC, datetime, timedelta

from core.passwords import _DUMMY_HASH, hash_password, verify_password
from db import db
from utils import ApiError

PIN_MAX_FAILED, PIN_LOCK_MINUTES, PENDING_CAP = 5, 15, 100
WRONG = "Company code, phone or PIN is wrong"
LOCKED = "Too many wrong PINs. Try again in 15 minutes or ask your Owner."
NO_CODE = "This company code does not exist"
TOO_MANY = "Too many requests — try again later"
HARDER = "Choose a harder PIN"
CODE_RX = re.compile(r"^[A-Z]{2}\d{4}$")


def code_prefix(name: str) -> str:
    """REQ-931/932: first two letters of the first word; if it has fewer, the first two letters A–Z in the name."""
    words = (name or "").upper().split()
    first = re.sub(r"[^A-Z]", "", words[0]) if words else ""
    pool = first if len(first) >= 2 else re.sub(r"[^A-Z]", "", (name or "").upper())
    return (pool + "XX")[:2]


def norm_code(code: str | None) -> str:
    return re.sub(r"\s", "", code or "").upper()


def norm_phone(phone: str | None) -> str | None:
    """A 10-digit Indian mobile (6–9 first); +91 / 0 / spaces / dashes are tolerated."""
    d = re.sub(r"\D", "", phone or "")
    if len(d) == 12 and d.startswith("91"):
        d = d[2:]
    elif len(d) == 11 and d.startswith("0"):
        d = d[1:]
    return d if re.fullmatch(r"[6-9]\d{9}", d) else None


def pin_problem(pin: str, phone: str | None = None) -> str | None:
    """REQ-942/943: exactly 6 digits; refuse repeats, runs (123456 / 654321 / 890123…), short cycles and phone digits."""
    if not re.fullmatch(r"\d{6}", pin or ""):
        return "PIN must be exactly 6 digits"
    steps = {(int(b) - int(a)) % 10 for a, b in zip(pin, pin[1:], strict=False)}
    if len(steps) == 1 and steps <= {0, 1, 9}:
        return HARDER
    if pin[:2] * 3 == pin or pin[:3] * 2 == pin:
        return HARDER
    if phone and (pin == phone[-6:] or pin == phone[:6]):
        return HARDER
    return None


def check_pin(pin: str, phone: str | None = None) -> str:
    if msg := pin_problem(pin, phone):
        raise ApiError(422, msg, "WEAK_PIN" if msg == HARDER else "BAD_PIN")
    return pin


def hash_pin(pin: str) -> str:
    return hash_password(pin)  # REQ-971: the same slow salted bcrypt scheme as passwords


def verify_pin(pin: str, hashed: str | None) -> bool:
    return verify_password(pin or "", hashed or _DUMMY_HASH) and bool(hashed)  # constant cost when there is no hash


async def ahash_pin(pin: str) -> str:
    """SPD1: hashing a PIN off the event loop too (bcrypt ~220 ms)."""
    return await asyncio.to_thread(hash_pin, pin)


async def averify_pin(pin: str, hashed: str | None) -> bool:
    """PN1: the same check in a worker thread — bcrypt (~220 ms) releases the GIL, so the API's loop keeps serving."""
    return await asyncio.to_thread(verify_pin, pin, hashed)


async def company_by_code(code: str | None) -> dict | None:
    c = norm_code(code)
    if not CODE_RX.match(c):
        return None
    doc = await db.companies.find_one({"company_code": c}, {"_id": 0, "id": 1, "name": 1, "company_code": 1})
    if doc:  # MC1: a company code names the company — the staff request / PIN sign-in runs as it
        __import__("core.company_scope", fromlist=["x"]).set_company(doc["id"])
    return doc


def owner_email() -> str:
    from services import first_launch

    return first_launch.owner_email()


def is_owner(user: dict) -> bool:
    """The home company's bootstrap Owner, or a new company's creator (MC2: users.is_company_owner + owner_user_id)."""
    if user.get("is_company_owner"):
        return True
    return bool(owner_email()) and (user.get("email") or "").lower() == owner_email()


def is_super(user: dict) -> bool:
    from services import rbac

    return rbac.SUPER in (user.get("role_names") or []) or user.get("role_name") == rbac.SUPER


def require_power(user: dict, what: str = "this") -> None:
    """REQ-938/958: Owner and Super Admins only; not a grantable permission (outside Section-access ticks)."""
    if not (is_owner(user) or is_super(user)):
        raise ApiError(403, f"Only the Owner or a Super Admin can do {what}", "OWNER_OR_SUPER_ADMIN_ONLY")


async def target_is_super(target: dict) -> bool:
    from services import rbac

    ids = list({*(target.get("role_ids") or []), target.get("role_id")} - {None})
    return bool(await db.roles.count_documents({"id": {"$in": ids}, "name": rbac.SUPER}))


async def guard_pin_target(actor: dict, target: dict) -> None:
    """REQ-965/966: a Super Admin's PIN only by the Owner; the Owner's PIN only by the Owner."""
    require_power(actor, "Set PIN")
    if is_owner(target) and not is_owner(actor):
        raise ApiError(403, "Only the Owner can set the Owner's PIN", "OWNER_ONLY")
    if actor["id"] != target["id"] and await target_is_super(target) and not is_owner(actor):
        raise ApiError(403, "Only the Owner can set a Super Admin's PIN", "OWNER_ONLY")


async def approver_ids(company_id: str) -> list[str]:
    from services import rbac

    sa = [r["id"] async for r in db.roles.find({"company_id": company_id, "name": rbac.SUPER}, {"_id": 0, "id": 1})]
    q = {"company_id": company_id, "is_active": True,
         "$or": [{"role_id": {"$in": sa}}, {"role_ids": {"$in": sa}}, {"email": owner_email() or "-"}]}  # fmt: skip
    return [u["id"] async for u in db.users.find(q, {"_id": 0, "id": 1})]


def lock_until() -> str:
    return (datetime.now(UTC) + timedelta(minutes=PIN_LOCK_MINUTES)).isoformat()


def is_locked(user: dict) -> bool:
    lu = user.get("pin_locked_until")
    return bool(lu) and datetime.fromisoformat(lu) > datetime.now(UTC)


async def count_wrong(user_id: str) -> int:
    """Q-176: wrong PINs inside one rolling 15-minute window (the window restarts with the first wrong try after it)."""
    now = datetime.now(UTC)
    since = (now - timedelta(minutes=PIN_LOCK_MINUTES)).isoformat()
    fresh = {"$gt": [{"$ifNull": ["$pin_fail_since", ""]}, since]}
    r = await db.users.find_one_and_update(
        {"id": user_id},
        [
            {
                "$set": {
                    "pin_failed": {"$cond": [fresh, {"$add": [{"$ifNull": ["$pin_failed", 0]}, 1]}, 1]},
                    "pin_fail_since": {"$cond": [fresh, "$pin_fail_since", now.isoformat()]},
                }
            }
        ],  # fmt: skip
        projection={"_id": 0, "pin_failed": 1},
        return_document=True,
    )
    return r["pin_failed"]


async def pin_check(user: dict, pin: str, ip: str, on_ok: dict | None = None) -> str:
    """B3: the staff-PIN check and its lockout (5 wrong in 15 minutes → locked 15 minutes), shared by the website
    sign-in and the owner-app link (OA1 REQ-1134). Returns ok | pin_locked | pin_locked_now | pin_wrong."""
    if is_locked(user):
        return "pin_locked"
    if not await averify_pin(pin, user.get("pin_hash")):
        if await count_wrong(user["id"]) >= PIN_MAX_FAILED:
            from utils import write_audit

            await db.users.update_one({"id": user["id"]}, {"$set": {"pin_locked_until": lock_until(), "pin_failed": 0}})
            await write_audit(user, "staff.locked", "user", user["id"], after={"locked_for": "15 minutes"}, ip=ip)
            return "pin_locked_now"
        return "pin_wrong"
    await db.users.update_one(
        {"id": user["id"]}, {"$set": {"pin_failed": 0, "pin_locked_until": None, **(on_ok or {})}}
    )
    return "ok"


def login_id(code: str, phone: str | None) -> str:
    """The identifier staff sign-in rows carry (masked in history as "98•••@kk5524"); never a real email, so the email
    login's per-identifier lock never counts PIN tries."""
    return f"{phone or '?'}@{norm_code(code).lower()[:12] or '?'}"


def staff_email(phone: str, company_id: str) -> str:
    """users.email is unique and required today; a phone-only login gets an unusable placeholder (.local never passes
    the email-login validator), so the email index and email login stay exactly as they are."""
    return f"{phone}.{company_id[:8]}@phone-login.local"


PLACEHOLDER_DOMAIN = "@phone-login.local"
