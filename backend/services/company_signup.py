"""MC2 (REQ-1018…1026, 1032/1033): create a new company in one all-or-nothing step, email codes, Owner PIN reset by email.
The new company gets roles/masters from the code-defined template (services.company_template) — never read from KKT's DB."""

import hashlib
import logging
import os
import re
import secrets
from datetime import datetime, timedelta, timezone

from pymongo.errors import DuplicateKeyError

from core import company_scope as cs
from core.passwords import ahash_password
from db import db
from services import company_template as T
from services import staff_auth as S
from utils import ApiError, base_doc, new_id, now_iso, write_audit

logger = logging.getLogger(__name__)
SINK_DOMAIN = "@kkt-test.invalid"
CODE_MINUTES, CODE_TRIES, RESET_MINUTES, IP_PER_DAY = 10, 5, 15, 3
EXPIRED = "Code expired — start again"
EMAIL_TAKEN = "This email already has a BillPe login. Use another email."
CREATE_FAILED = "Could not create the company — please try again"
CODE_TAKEN = "Already taken — try other digits"
EMAIL_RX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
FAULT = {"at": None}  # Q-198 fault injection (tests only): the step name to fail at


def enabled() -> bool:
    """Q-203: unset / anything else = off. "preview" = on only on a preview host (the shipped .env value, so the same
    file boots production with sign-up off). "on" = on everywhere (an explicit production decision)."""
    v = os.environ.get("COMPANY_SIGNUP_ENABLED", "").strip().lower()
    return v == "on" or (v == "preview" and not is_production())


def is_production() -> bool:
    import supa

    return supa.env_name() != "preview"


def _h(v: str) -> str:
    return hashlib.sha256(v.encode()).hexdigest()


def mask_email(e: str) -> str:
    local, _, dom = (e or "").partition("@")
    return f"{local[:1]}•••@{dom}" if dom else "•••"


def mask_phone(p: str | None) -> str:
    return f"•••••{p[-5:]}" if p and len(p) >= 5 else "—"


async def ensure_indexes() -> None:
    await db.signup_requests.create_index("expires_dt", expireAfterSeconds=0)
    await db.signup_requests.create_index([("ip", 1), ("created_dt", 1)])
    await db.owner_reset_tokens.create_index("expires_dt", expireAfterSeconds=0)
    await db.owner_reset_tokens.create_index("token_hash", unique=True)
    await db.test_email_sink.create_index("at")
    await db.platform_log.create_index([("at", -1)])
    await stamp_login_history()


async def stamp_login_history() -> None:
    """Idempotent: sign-in rows of new-company users written before they carried company_id get it (Q-197)."""
    with cs.platform("MC2 login history stamp"):
        for c in await db.companies.find({"created_via": "signup"}, {"_id": 0, "id": 1}).to_list(None):
            ids = [u["id"] for u in await db.users.find({"company_id": c["id"]}, {"_id": 0, "id": 1}).to_list(None)]
            for coll in ("login_events", "login_events_archive"):
                await db[coll].update_many(
                    {"user_id": {"$in": ids}, "company_id": None}, {"$set": {"company_id": c["id"]}}
                )


async def send_email(to: str, subject: str, html: str, kind: str) -> str:
    """@kkt-test.invalid never leaves the server: it lands in test_email_sink — and that sink is refused on production."""
    if to.lower().endswith(SINK_DOMAIN):
        if is_production():
            raise ApiError(400, "Test addresses are not allowed here", "TEST_SINK_REFUSED")
        await db.test_email_sink.insert_one({"id": new_id(), "to": to.lower(), "subject": subject, "html": html,
                                             "kind": kind, "at": now_iso()})  # fmt: skip
        return "sink"
    from services.messaging.adapters import EmailResend

    status, _, err = await EmailResend().send({"to": to, "subject": subject, "body_html": html})
    if status != "sent":
        logger.warning("MC2 %s email to %s not sent: %s", kind, mask_email(to), err)
    return status


def full_code(name: str, digits: str) -> str | None:
    d = (digits or "").strip()
    return f"{S.code_prefix(name)}{d}" if re.fullmatch(r"\d{4}", d) else None


async def code_available(code: str) -> bool:
    return not await db.companies.find_one({"company_code": code}, {"_id": 1})


async def email_taken(email: str) -> bool:
    with cs.platform("MC2 signup: emails are unique across BillPe"):
        return bool(await db.users.find_one({"email": email.lower()}, {"_id": 1}))


def _validate(b: dict) -> dict:
    name = (b.get("company_name") or "").strip()
    if len(name) < 2:
        raise ApiError(422, "Enter the company name", "VALIDATION_ERROR")
    if b.get("state") not in T.STATES:
        raise ApiError(422, "Choose your state", "VALIDATION_ERROR")
    if len((b.get("full_name") or "").strip()) < 2:
        raise ApiError(422, "Enter your full name", "VALIDATION_ERROR")
    phone = S.norm_phone(b.get("phone"))
    if not phone:
        raise ApiError(422, "Enter a 10-digit mobile number", "VALIDATION_ERROR")
    email = (b.get("email") or "").strip().lower()
    if not EMAIL_RX.match(email):
        raise ApiError(422, "Enter a valid email", "VALIDATION_ERROR")
    if b.get("pin") != b.get("pin_confirm"):
        raise ApiError(422, "PINs do not match", "VALIDATION_ERROR")
    S.check_pin(b.get("pin") or "", phone)
    code = full_code(name, b.get("digits") or "")
    if not code:
        raise ApiError(422, "Enter 4 digits for the company code", "VALIDATION_ERROR")
    return {"company_name": name, "state": b["state"], "full_name": b["full_name"].strip(), "phone": phone,
            "email": email, "pin": b["pin"], "code": code}  # fmt: skip


async def start(b: dict, ip: str) -> dict:
    if not enabled():
        raise ApiError(404, "Not found", "NOT_FOUND")
    v = _validate(b)
    if v["email"].endswith(SINK_DOMAIN) and is_production():
        raise ApiError(400, "Test addresses are not allowed here", "TEST_SINK_REFUSED")
    if await email_taken(v["email"]):
        raise ApiError(409, EMAIL_TAKEN, "EMAIL_TAKEN")
    if not await code_available(v["code"]):
        raise ApiError(409, CODE_TAKEN, "CODE_TAKEN")
    day = datetime.now(timezone.utc) - timedelta(days=1)
    if await db.signup_requests.count_documents({"ip": ip, "done": True, "created_dt": {"$gte": day}}) >= IP_PER_DAY:
        raise ApiError(429, "Too many new companies from this device today", "SIGNUP_IP_LIMIT")
    code = f"{secrets.randbelow(10**6):06d}"
    now = datetime.now(timezone.utc)
    rid = new_id()
    doc = {"id": rid, **{k: v[k] for k in ("company_name", "state", "full_name", "phone", "email", "code")},
           "pin_hash": await S.ahash_pin(v["pin"]), "code_hash": _h(code), "tries": 0, "done": False, "ip": ip,
           "created_dt": now, "expires_dt": now + timedelta(minutes=CODE_MINUTES)}  # fmt: skip
    await db.signup_requests.insert_one(doc)
    html = (f"<p>Your BillPe code is <b>{code}</b>.</p><p>It works for {CODE_MINUTES} minutes. "
            "If you did not ask to create a company, ignore this email.</p>")  # fmt: skip
    await send_email(v["email"], f"{code} is your BillPe code", html, "signup_code")
    return {"request_id": rid, "masked_email": mask_email(v["email"]), "company_code": v["code"]}


async def verify(rid: str, code: str, ip: str) -> dict:
    if not enabled():
        raise ApiError(404, "Not found", "NOT_FOUND")
    req = await db.signup_requests.find_one({"id": rid, "done": False}, {"_id": 0})
    if not req or req["expires_dt"].replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        await db.signup_requests.delete_one({"id": rid, "done": False})
        raise ApiError(410, EXPIRED, "CODE_EXPIRED")
    if not secrets.compare_digest(_h((code or "").strip()), req["code_hash"]):
        r = await db.signup_requests.find_one_and_update({"id": rid}, {"$inc": {"tries": 1}}, return_document=True)
        if (r or {}).get("tries", CODE_TRIES) >= CODE_TRIES:
            await db.signup_requests.delete_one({"id": rid})
            raise ApiError(410, EXPIRED, "CODE_EXPIRED")
        raise ApiError(400, "Wrong code — check the email and try again", "CODE_WRONG")
    claimed = await db.signup_requests.find_one_and_update({"id": rid, "done": False}, {"$set": {"done": "creating"}})
    if not claimed:
        raise ApiError(410, EXPIRED, "CODE_EXPIRED")
    try:
        owner = await create_company(req, ip)
    except ApiError:
        await db.signup_requests.update_one({"id": rid}, {"$set": {"done": False}})
        raise
    await db.signup_requests.update_one({"id": rid}, {"$set": {"done": True, "company_id": owner["company_id"]},
                                                       "$unset": {"pin_hash": "", "code_hash": ""}})  # fmt: skip
    return owner


def _fault(step: str) -> None:
    if FAULT["at"] == step:
        raise RuntimeError(f"MC2 fault injected at {step}")


async def create_company(req: dict, ip: str) -> dict:
    """All-or-nothing (REQ-1023/1024): every row carries the new company id; any failure deletes all of them by that
    id (compensating cleanup) — the code claim (unique company_code) is the first write and the last thing removed."""
    cid, uid = new_id(), new_id()
    done: list[str] = []
    try:
        _fault("company")
        company = {**base_doc(None, cid), "id": cid, "company_id": cid, "name": req["company_name"],
                   "brand": req["company_name"], "short_code": req["code"], "company_code": req["code"],
                   "legal_name": None, "address": {"state": req["state"]}, "state": req["state"], "gstin": None,
                   "pan": None, "logo_url": None, "financial_year_start_month": 4, "receipt_prefix": req["code"][:2],
                   "status": "Active", "owner_user_id": uid, "profile": {"wording": "standard_english"}, "portal_enabled": False, "public_site_enabled": False,
                   "created_via": "signup", "is_tscheck": req["email"].endswith(SINK_DOMAIN)}  # fmt: skip
        try:
            await db.companies.insert_one(company)
        except DuplicateKeyError:
            raise ApiError(409, CODE_TAKEN, "CODE_TAKEN") from None
        done.append("companies")
        with cs.use_company(cid, "mc2.create_company"):
            roles = {}
            _fault("roles")
            for name, spec in T.roles():
                roles[name] = {**base_doc(None, cid), "name": name, "description": spec["description"],
                               "permissions": spec["permissions"], "is_system": True}  # fmt: skip
            await db.roles.insert_many([dict(r) for r in roles.values()])
            done.append("roles")
            _fault("masters")
            for coll, rows in T.masters():
                await db[coll].insert_many([{**base_doc(None, cid), **r} for r in rows])
                done.append(coll)
            _fault("owner")
            sa = roles[T.SUPER]
            owner = {**base_doc(None, cid), "id": uid, "name": req["full_name"], "email": req["email"],
                     "verified_email": req["email"], "phone": req["phone"], "pin_phone": req["phone"],
                     "pin_hash": req["pin_hash"], "pin_temp": False, "role_id": sa["id"], "role_ids": [sa["id"]],
                     "project_scope": ["*"], "password_hash": await ahash_password(secrets.token_urlsafe(32)),
                     "must_change_password": False, "mfa_enabled": False, "password_history": [],
                     "failed_attempts": 0, "locked_until": None, "login_kind": "phone",
                     "is_company_owner": True, "is_demo": False}  # fmt: skip
            await db.users.insert_one(owner)
            done.append("users")
            _fault("final")
            _fault("audit")  # history rows are append-only: the audit row is the last write (the commit point)
            await write_audit(None, "company.create", "company", cid, company_id=cid, ip=ip,
                              before={"name": req["company_name"]},  # the name is the row's record label
                              after={"name": req["company_name"], "company_code": req["code"], "state": req["state"],
                                     "owner": req["full_name"]})  # fmt: skip
        await platform_log("company.create", cid, None, {"code": req["code"], "name": req["company_name"]})
        owner.pop("_id", None)
        return owner
    except Exception as e:
        await purge_rows(cid, done)
        if isinstance(e, ApiError):
            raise
        logger.exception("MC2 create company failed — cleaned up")
        raise ApiError(500, CREATE_FAILED, "CREATE_FAILED") from None


async def purge_rows(cid: str, colls: list[str]) -> None:
    with cs.use_company(cid, "mc2.cleanup"):
        for c in reversed(colls):
            if c == "companies":
                continue
            await db[c].delete_many({"company_id": cid})
    if "companies" in colls:
        await db.companies.delete_one({"id": cid})


async def platform_log(action: str, company_id: str | None, actor: dict | None, detail: dict) -> None:
    await db.platform_log.insert_one({"id": new_id(), "action": action, "company_id": company_id,
                                      "actor": (actor or {}).get("name") or "system",
                                      "actor_id": (actor or {}).get("id"), "detail": detail, "at": now_iso()})  # fmt: skip


async def request_owner_reset(company_code: str, phone: str, base_url: str) -> None:
    """REQ-1032: always the same answer; a link only when the code + phone name that company's Owner."""
    c = await db.companies.find_one({"company_code": S.norm_code(company_code)}, {"_id": 0})
    p = S.norm_phone(phone)
    if not c or not p or not c.get("owner_user_id") or c.get("status") == "Suspended":
        return
    with cs.use_company(c["id"], "mc2.owner_reset"):
        u = await db.users.find_one({"id": c["owner_user_id"], "pin_phone": p, "is_active": True}, {"_id": 0})
    if not u or not u.get("verified_email"):
        return
    tok = secrets.token_urlsafe(32)
    now = datetime.now(timezone.utc)
    await db.owner_reset_tokens.insert_one({"id": new_id(), "token_hash": _h(tok), "user_id": u["id"],
                                            "company_id": c["id"], "used": False, "created_dt": now,
                                            "expires_dt": now + timedelta(minutes=RESET_MINUTES)})  # fmt: skip
    link = f"{base_url.rstrip('/')}/owner-reset?t={tok}"
    html = (f"<p>Tap to set a new PIN for {c['name']}: <a href=\"{link}\">{link}</a></p>"
            f"<p>The link works once, for {RESET_MINUTES} minutes. If you did not ask, ignore this email.</p>")  # fmt: skip
    await send_email(u["verified_email"], "Reset your BillPe Owner PIN", html, "owner_reset")


async def confirm_owner_reset(tok: str, pin: str, pin_confirm: str, ip: str) -> None:
    if pin != pin_confirm:
        raise ApiError(422, "PINs do not match", "VALIDATION_ERROR")
    t = await db.owner_reset_tokens.find_one({"token_hash": _h(tok or ""), "used": False}, {"_id": 0})
    if not t or t["expires_dt"].replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        raise ApiError(410, "This link has expired — ask for a new one", "LINK_EXPIRED")
    with cs.use_company(t["company_id"], "mc2.owner_reset"):
        u = await db.users.find_one({"id": t["user_id"]}, {"_id": 0})
        S.check_pin(pin, u.get("pin_phone"))
        r = await db.owner_reset_tokens.update_one({"id": t["id"], "used": False}, {"$set": {"used": True}})
        if not r.modified_count:
            raise ApiError(410, "This link has expired — ask for a new one", "LINK_EXPIRED")
        await end_sessions_and_set_pin(u["id"], pin, temp=False)
        await write_audit(u, "staff.pin_reset_email", "user", u["id"], company_id=t["company_id"], ip=ip,
                          before={}, after={"how": "Owner reset link by email"})  # fmt: skip


async def end_sessions_and_set_pin(user_id: str, pin: str, temp: bool) -> None:
    upd = {"pin_hash": await S.ahash_pin(pin), "pin_temp": temp, "pin_failed": 0, "pin_locked_until": None,
           "pin_changed_at": now_iso(), "updated_at": now_iso()}  # fmt: skip
    await db.users.update_one({"id": user_id}, {"$set": upd, "$inc": {"session_epoch": 1}})
    await db.refresh_tokens.update_many({"user_id": user_id, "revoked": False},
                                        {"$set": {"revoked": True, "revoked_at": now_iso(), "reason": "pin_reset"}})  # fmt: skip
