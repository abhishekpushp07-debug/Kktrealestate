"""EL1 (REQ-1370…1385): the home company's Emergency Lock. The codes are stored only as bcrypt(peppered code); a wrong
code answers exactly like a wrong PIN (one real-or-dummy bcrypt on every wrong-PIN path, alerts in the background)."""

import asyncio
import base64
import hashlib
import hmac
import logging
import os
import re
from datetime import UTC, datetime, timedelta

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

from core import company_scope as cs
from core.types import base_doc, new_id, now_iso
from db import db
from services import clock
from services import staff_auth as S
from utils import ApiError, write_audit

log = logging.getLogger(__name__)
LOCKED = (409, "Locked", "LOCKED")
NOT_FOUND = (404, "Not found", "NOT_FOUND")
DEVICE_TRIES, DEVICE_WINDOW, DEVICE_BLOCK = 5, timedelta(minutes=15), timedelta(minutes=60)
COMPANY_TRIES, COMPANY_WINDOW, SLOW_FOR, SLOW_GAP = 30, timedelta(minutes=60), timedelta(minutes=60), 60
_PEPPER: dict = {}


def _pepper() -> bytes:
    """HKDF from the existing server secret (no new env variable); a rotated secret means the Owner sets the codes again."""
    key = os.environ.get("ENCRYPTION_KEY") or os.environ["JWT_SECRET"]
    if key not in _PEPPER:
        _PEPPER.clear()
        _PEPPER[key] = HKDF(algorithm=hashes.SHA256(), length=32, salt=None, info=b"kkt-el-pepper-v1").derive(
            key.encode()
        )
    return _PEPPER[key]


def _prep(code: str) -> str:
    return base64.b64encode(
        hmac.new(_pepper(), code.encode(), hashlib.sha256).digest()
    ).decode()  # 44 chars < bcrypt 72


def fingerprint() -> str:
    return hmac.new(_pepper(), b"el-fp", hashlib.sha256).hexdigest()[:16]


def trivial(code: str) -> bool:
    steps = {(int(b) - int(a)) % 10 for a, b in zip(code, code[1:], strict=False)}
    return len(steps) == 1 and steps <= {0, 1, 9}


async def home() -> str:
    from services.company_home import home_company_id

    return await home_company_id()


async def codes(cid: str | None) -> dict | None:
    if not cid:
        return None
    with cs.platform("EL: the lock codes of one company"):
        c = await db.el_codes.find_one({"company_id": cid}, {"_id": 0})
    return c if c and c.get("fp") == fingerprint() else None


async def _match(code: str, hashed: str | None) -> bool:
    return await S.averify_pin(_prep(code), hashed)  # REQ-1379: one bcrypt, real or dummy (PN1: off the loop)


async def equals_lock(cid: str | None, pin: str) -> bool:
    """REQ-1372: a staff PIN may never equal the lock code (one bcrypt; companies without codes pay the dummy)."""
    c = await codes(cid) if cid == await home() else None
    return await _match(pin, (c or {}).get("lock"))


async def refuse_lock_pin(cid: str | None, pin: str) -> None:
    if await equals_lock(cid, pin):
        raise ApiError(422, S.HARDER, "WEAK_PIN")  # the normal "choose another PIN" answer, never why


def gone(cid: str | None) -> None:
    """REQ-1376: a public link of a locked company answers as not found."""
    if cid and cid in cs.LOCKED:
        raise ApiError(*NOT_FOUND)


async def gone_home() -> None:
    if cs.LOCKED and await home() in cs.LOCKED:
        raise ApiError(*NOT_FOUND)


def _bg(coro) -> None:
    t = asyncio.get_running_loop().create_task(coro)
    _TASKS.add(t)
    t.add_done_callback(_TASKS.discard)


_TASKS: set = set()


async def _alert(cid: str, title: str, ip: str, dev: str) -> None:
    """REQ-1382: the Owner gets an in-app notification and (if configured) an email. Never the code."""
    try:
        with cs.use_company(cid, "el.alert"):
            owner = await db.users.find_one(
                {"company_id": cid, "email": S.owner_email()}, {"_id": 0, "id": 1, "email": 1}
            )
            if not owner:
                return
            when = clock.now(clock.business_tz()).strftime("%d %b %Y %H:%M")
            body = f"{title} · {when} · IP {ip} · device {dev[-6:]}"
            await db.notifications.insert_one({**base_doc(None, cid), "ttl_dt": datetime.now(UTC), "user_id": owner["id"],
                                               "title": title, "body": body, "kind": "emergency_lock",
                                               "entity_type": "company", "entity_id": cid, "link": None,
                                               "read": False, "created_at": now_iso()})  # fmt: skip
        from services.company_signup import send_email

        await send_email(owner["email"], f"BillPe: {title}", f"<p>{body}</p>", "emergency_lock")
    except Exception:
        log.exception("EL alert failed")


async def _history(cid: str, action: str, title: str, ip: str, dev: str, via: str) -> None:
    after = {"title": title, "via": via, "device": dev[-6:] if dev else ""}
    await write_audit({"id": None, "name": "Emergency Lock", "company_id": cid}, action, "company", cid, after=after,
                      ip=ip, company_id=cid)  # fmt: skip


async def lock(cid: str, via: str, ip: str, dev: str) -> None:
    """REQ-1373/1377/1384: one action for website, app and panic. Every session ends; nothing is deleted."""
    with cs.platform("EL: lock the company"):
        await db.companies.update_one(
            {"id": cid}, {"$set": {"status": "Locked", "locked_at": now_iso(), "updated_at": now_iso()}}
        )
    cs.set_locked(cid, True)
    with cs.use_company(cid, "el.lock"):
        await db.users.update_many({"company_id": cid}, {"$inc": {"session_epoch": 1}})
        ids = [u["id"] for u in await db.users.find({"company_id": cid}, {"_id": 0, "id": 1}).to_list(None)]
    await db.refresh_tokens.update_many({"user_id": {"$in": ids}, "revoked": False},
                                        {"$set": {"revoked": True, "revoked_at": now_iso(), "reason": "locked"}})  # fmt: skip
    await _history(cid, "el.locked", "Company locked", ip, dev, via)
    _bg(_alert(cid, "Company locked (Emergency Lock)", ip, dev))


async def unlock(cid: str, via: str, ip: str, dev: str) -> None:
    """REQ-1378: the curtain lifts; sessions stay ended."""
    with cs.platform("EL: unlock the company"):
        await db.companies.update_one(
            {"id": cid}, {"$set": {"status": "Active", "unlocked_at": now_iso(), "updated_at": now_iso()}}
        )
    cs.set_locked(cid, False)
    await _history(cid, "el.unlocked", "Company unlocked", ip, dev, via)
    _bg(_alert(cid, "Company unlocked (Emergency Lock)", ip, dev))


async def _count(q: dict) -> int:
    with cs.platform("EL: try counters"):
        return await db.el_tries.count_documents(q)


async def _throttle(cid: str, now: datetime) -> tuple[bool, bool]:
    """(slow, gap_ok): company-wide > 30 wrong in 60 min → 1 try per minute for 60 min (REQ-1381)."""
    with cs.platform("EL: company throttle"):
        st = await db.el_state.find_one({"company_id": cid}, {"_id": 0})
    slow = bool(st and st.get("slow_until", "") > now.isoformat())
    gap_ok = not slow or not st.get("last_try") or st["last_try"] <= (now - timedelta(seconds=SLOW_GAP)).isoformat()
    return slow, gap_ok


async def _wrong(cid: str, dev: str, now: datetime, hidden: bool) -> None:
    with cs.platform("EL: count a wrong try"):
        await db.el_tries.insert_one({"id": new_id(), "company_id": cid, "device": dev if hidden else "", "hidden": hidden,
                                      "at": now.isoformat(), "at_dt": now})  # fmt: skip
        if (
            hidden
            and await _count({"company_id": cid, "device": dev, "at": {"$gt": (now - DEVICE_WINDOW).isoformat()}})
            >= DEVICE_TRIES
        ):
            await db.el_blocks.update_one({"company_id": cid, "device": dev},
                                          {"$set": {"until": (now + DEVICE_BLOCK).isoformat()}}, upsert=True)  # fmt: skip
        if await _count({"company_id": cid, "at": {"$gt": (now - COMPANY_WINDOW).isoformat()}}) > COMPANY_TRIES:
            st = await db.el_state.find_one({"company_id": cid}, {"_id": 0, "slow_until": 1})
            if not (st and st.get("slow_until", "") > now.isoformat()):
                await db.el_state.update_one({"company_id": cid}, {"$set": {"slow_until": (now + SLOW_FOR).isoformat()}},
                                             upsert=True)  # fmt: skip


async def attempt(cid: str | None, code: str, ip: str, dev: str, hidden: bool, via: str) -> str | None:
    """REQ-1373/1378/1380/1381: 'locked' / 'unlocked' / None (= answer as a wrong PIN). Exactly one bcrypt on every path.
    hidden = a 10-digit entry or a 6-digit one with no user found; else a real person's wrong PIN (B3 path)."""
    now = datetime.now(UTC)
    kind = "unlock" if re.fullmatch(r"\d{10}", code or "") else "lock" if re.fullmatch(r"\d{6}", code or "") else None
    c = await codes(cid) if kind and cid and cid == await home() else None
    if not c:
        await _match(code or "", None)
        return None
    with cs.platform("EL: device block"):
        blocked = hidden and await db.el_blocks.find_one(
            {"company_id": cid, "device": dev, "until": {"$gt": now.isoformat()}}
        )
    slow, gap_ok = await _throttle(cid, now)
    if blocked or (slow and (not hidden or not gap_ok)):
        await _match(code, None)
        ok = False
    else:
        ok = await _match(code, c[kind])
        if hidden and slow:
            with cs.platform("EL: throttle clock"):
                await db.el_state.update_one({"company_id": cid}, {"$set": {"last_try": now.isoformat()}})
    if ok:
        if kind == "lock":
            await lock(cid, via, ip, dev) if cid not in cs.LOCKED else None
            return "locked"
        if cid in cs.LOCKED:
            await unlock(cid, via, ip, dev)
            return "unlocked"
        return None
    await _wrong(cid, dev, now, hidden)
    if hidden:  # REQ-1382: every hidden try is in history and alerted; a real person's wrong PIN stays a B3 matter
        _bg(_history(cid, "el.try_refused", "Emergency Lock: wrong code", ip, dev, via))
        _bg(_alert(cid, "Emergency Lock: a wrong code was typed", ip, dev))
    return None


async def is_locked(cid: str | None) -> bool:
    return bool(cid) and cid in cs.LOCKED
