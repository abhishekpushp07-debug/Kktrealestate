"""Phase OA1: the owner app's link routes (/api/owner-app/v1: link, unlink, lock-state, me) and the Owner's website list
(/api/owner-app/admin). Phase OA2: catalog, reports/{id}, health, unlock and the website's Report health. Home company
(KKT) only: any other company gets 404 (REQ-1149)."""

import asyncio
import contextlib
import json
import logging
import os
import re
import time
from datetime import UTC, date, datetime, timedelta

import orjson
from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import JSONResponse
from pydantic import Field, model_validator
from pymongo import WriteConcern

from core import company_scope as cs
from core.errors import ApiError
from db import db
from deps import JWT_SECRET, _apply_perms, _current_roles_version, enforce_rate_limit, get_current_user
from reports_powerful import base as B
from reports_powerful.fin1 import clock
from routers import history as HR
from routers import owner_app_books as BKS
from routers import powerful as PW
from routers import roznamcha as RZ
from routers import universal as UR
from services import emergency_lock as EL
from services import loadshed, rbac, ttlcache
from services import owner_app as O
from services import owner_app_drill as DR
from services import owner_app_reports as OR
from services import staff_auth as S
from services.p5_label import p5, p5_json_bytes
from services.report_access import may_open
from utils import StrictModel, client_ip, now_iso, write_audit

router = APIRouter(prefix="/owner-app/v1", tags=["owner-app"])
admin = APIRouter(prefix="/owner-app/admin", tags=["owner-app"])
WRONG = (401, S.WRONG, "INVALID_CREDENTIALS")  # B3's one generic refusal (REQ-1134/1135)
WRONG_EMAIL = (401, "Company code, email or PIN is wrong", "INVALID_CREDENTIALS")  # LE1: the email body's one refusal
REVOKED = (401, "This phone is not linked", "LINK_REVOKED")
NOT_FOUND = (404, "Not found", "NOT_FOUND")
NO_STORE = {"Cache-Control": "no-store"}
log = logging.getLogger(__name__)
HIDDEN = {"pin_hash": 0, "password_hash": 0, "mfa_secret": 0, "password_history": 0}  # get_current_user's projection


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


# r1 (REQ-1180…1188): per process, at most COLD["max"] owner-app cold engine builds at once; a cold request waits for a
# slot at most COLD["wait_s"], and at most COLD["line"] wait; otherwise 429 SLOW_DOWN with Retry-After. Website routes
# never pass through here. Single-flight per key is ttlcache.cached's own in-flight join.
COLD = {"max": int(os.environ.get("OWNER_APP_MAX_COLD") or 2), "line": int(os.environ.get("OWNER_APP_COLD_LINE") or 20),
        "wait_s": 5.0, "retry_s": 5}  # fmt: skip
# r1 (REQ-1186): at most TURN["max"] owner-app calls are worked on at once per process (auth + cache read + paging);
# a burst of phones waits its turn (bounded, fixed line) instead of crowding the event loop in front of website requests
TURN = {"max": int(os.environ.get("OWNER_APP_MAX_ACTIVE") or 1), "line": int(os.environ.get("OWNER_APP_LINE") or 200),
        "wait_s": 5.0, "retry_s": 5}  # fmt: skip
BUILDS = {"engine": 0, "reused": 0, "slow_down": 0, "running": 0, "waiting": 0, "peak": 0}
TURNS = {"slow_down": 0, "running": 0, "waiting": 0, "peak": 0}
_SEM: dict = {}  # (gate, event loop) → its semaphore (one loop per server process; tests run several)


def _slow_down(st: dict, retry: int) -> ApiError:
    st["slow_down"] += 1
    return ApiError(429, "The owner app is busy — try again in a few seconds", "SLOW_DOWN", {"retry_after": retry})


@contextlib.asynccontextmanager
async def _gate(cfg: dict, st: dict):
    key = (id(cfg), asyncio.get_running_loop())
    sem = _SEM.get(key) or _SEM.setdefault(key, asyncio.Semaphore(cfg["max"]))
    if sem.locked():
        if st["waiting"] >= cfg["line"]:
            raise _slow_down(st, cfg["retry_s"])  # REQ-1184: the line is full, at once
        st["waiting"] += 1
        try:
            await asyncio.wait_for(sem.acquire(), cfg["wait_s"])
        except TimeoutError:
            raise _slow_down(st, cfg["retry_s"]) from None  # REQ-1183
        finally:
            st["waiting"] -= 1
    else:
        await sem.acquire()
    st["running"] += 1
    st["peak"] = max(st["peak"], st["running"])
    try:
        yield
    finally:
        st["running"] -= 1
        sem.release()


def cold_slot():
    return _gate(COLD, BUILDS)


async def turn():
    """The first dependency of every keyed owner-app call (device() needs it)."""
    async with _gate(TURN, TURNS):
        yield


async def device(request: Request, _turn=Depends(turn)) -> tuple[dict, dict]:
    """REQ-1141…1143: a valid device key of a linked phone whose person is active, still has the permission and whose
    company is not suspended; otherwise that key ends at once and every call answers 401 LINK_REVOKED (Q-237)."""
    return (await _lane(request))[0]


async def _lane(request: Request, rl: tuple | None = None) -> tuple[tuple[dict, dict], tuple | None]:
    """device(); with `rl` (bucket prefix, window) the reader's rate-limit count too. LANE1: on a checked key the data
    stamp, the fresh user/company check and that count go to the database together, not one after another."""
    home, key = await _home(), _bearer(request)
    if home in cs.LOCKED and request.url.path.rsplit("/", 1)[-1] not in ("lock-state", "unlock"):
        raise ApiError(*EL.LOCKED)  # EL1 REQ-1375: the app wipes its data and shows its cover
    if home in cs.RESETTING:
        raise ApiError(409, "Launch reset in progress — back in a few minutes", "LAUNCH_RESET")  # LR1 REQ-1885
    kh = key and O.sha(key)
    hit = _AUTH.get(kh) if kh else None
    n = counted = None
    if hit and hit[1] > time.monotonic():
        counted = hit[2][0]["id"]
        (stamp, on), n = await asyncio.gather(_fresh(home, hit[2][1]["id"]), _count(rl, counted))
        if not (hit[0] == stamp and on):
            hit = None
    else:
        hit, stamp = None, await ttlcache.data_stamp()
    if hit:
        link, user, co, eff = hit[2]  # r1: unchanged since this key was last checked (no audited write anywhere since)
    else:
        try:
            link, user, co, eff = await _check(request, home, key)
        except ApiError as e:
            if key and e.code == "LINK_REVOKED":
                loadshed.mark_bad(key)  # r5 (REQ-1292): its next calls get a pre-built 401 for a short while
            raise
        if counted != link["id"]:
            n = None  # counted for another link (or not yet): count below
        if len(_AUTH) > 5000:
            _AUTH.clear()
        timed = await db.user_direct_permissions.find_one(
            {"user_id": user["id"], "expires_at": {"$ne": None}}, {"_id": 1}
        )
        if not timed:  # a time-limited grant ends with no write: such a person is checked on every call
            _AUTH[kh] = (stamp, time.monotonic() + AUTH_TTL_S, (link, user, co, eff))
    loadshed.mark_good(key)  # r5 (REQ-1289): the real auth accepted it, so it uses the full lane
    seen = link.get("last_seen_at")
    if not seen or datetime.fromisoformat(seen) < datetime.now(UTC) - timedelta(seconds=60):
        link["last_seen_at"] = now_iso()
        await db.owner_app_links.update_one({"id": link["id"]}, {"$set": {"last_seen_at": link["last_seen_at"]}})
    cs.HIDE_EL.set(not S.is_owner(user))  # EL2: el.* history is the Owner's alone
    if rl and n is None:
        n = await _count(rl, link["id"])
    return (link, user | {"company": co or {}, "role_label": role_of(user, eff)}), n


async def _fresh(home: str, user_id: str) -> tuple[str, bool]:
    """LANE1: data_stamp() and _still_on() — the same five reads and values — in one database round trip ($unionWith;
    every collection keeps the company guard's own filter for that read)."""

    def sub(coll: str, q: dict, tag: str, *rest) -> dict:
        return {"$unionWith": {"coll": coll, "pipeline": [{"$match": cs.scope_filter(coll, "find", q)}, *rest,
                                                          {"$addFields": {"_lane": tag}}]}}  # fmt: skip

    rows = await db.read_model_marks.aggregate([
        {"$match": {"_id": "__v"}}, {"$addFields": {"_lane": "v"}},
        sub("cache_stamps", {}, "s", {"$limit": 50}),
        sub("ledger_entries", {}, "l", {"$sort": {"_id": -1}}, {"$limit": 1}, {"$project": {"_id": 1}}),
        sub("users", {"id": user_id, "company_id": home}, "u", {"$limit": 1}, {"$project": {"_id": 0, "is_active": 1}}),
        sub("companies", {"id": home}, "c", {"$limit": 1}, {"$project": {"_id": 0, "status": 1}}),
    ]).to_list(None)  # fmt: skip
    by: dict = {}
    for r in rows:
        by.setdefault(r.pop("_lane"), []).append(r)
    stamp = ttlcache.stamp_value(by.get("s", []), (by.get("l") or [None])[0], (by.get("v") or [{}])[0].get("v", 0))
    ttlcache.prime_stamp(stamp)
    u, co = (by.get("u") or [None])[0], (by.get("c") or [None])[0]
    return stamp, bool(u and u.get("is_active")) and (co or {}).get(
        "status"
    ) != "Suspended" and home not in cs.SUSPENDED


async def _count(rl: tuple | None, link_id: str) -> tuple | None:
    """enforce_rate_limit's shared sliding-window count (same rate_limits doc, every worker): (count, retry_after).
    LANE1: acknowledged by the primary (w:1) rather than journaled on a majority: the count is the same atomic $inc."""
    if not rl:
        return None
    now, win = datetime.now(UTC), rl[1]
    doc = await db.rate_limits.with_options(write_concern=WriteConcern(w=1)).find_one_and_update(
        {"bucket": f"{rl[0]}:{link_id}", "slot": int(now.timestamp() // win)},
        {"$inc": {"count": 1}, "$setOnInsert": {"expires_at": now + timedelta(seconds=win * 2)}},
        upsert=True,
        return_document=True,
    )
    return doc["count"], win - int(now.timestamp() % win)


# r1: a checked key is reused while the shared data stamp is unchanged (every revoke, unlink and role edit is an audited
# write and moves it, on every process) and for at most AUTH_TTL_S; never for a person with a time-limited grant
_AUTH: dict = {}
AUTH_TTL_S = 30


async def _still_on(home: str, user_id: str) -> bool:
    """r1: person active + company not suspended, read fresh on every call (an ops edit of either moves no stamp)."""
    u, co = await asyncio.gather(
        db.users.find_one({"id": user_id, "company_id": home}, {"_id": 0, "is_active": 1}),
        db.companies.find_one({"id": home}, {"_id": 0, "status": 1}),
    )
    return bool(u and u.get("is_active")) and (co or {}).get("status") != "Suspended" and home not in cs.SUSPENDED


async def lane_keys_loop():
    """r5: every process refreshes the linked keys' hashes for the owner-app lane (services/loadshed.set_linked)."""
    while True:
        try:
            home = await _home()
            rows = await db.owner_app_links.find(
                {"company_id": home, "status": {"$in": ["pending", *O.LIVE]}}, {"_id": 0, "key_hash": 1, "poll_hash": 1}
            ).to_list(
                loadshed.GOOD_MAX
            )  # a phone waiting for approval polls with its poll secret: never starved either
            loadshed.set_linked({h for r in rows for h in (r.get("key_hash"), r.get("poll_hash")) if h})
        except Exception:
            log.exception("owner-app lane keys refresh failed")
        await asyncio.sleep(loadshed.LINKED_REFRESH_S)


async def _check(request: Request, home: str, key: str) -> tuple:
    link = key and await db.owner_app_links.find_one(
        {"company_id": home, "key_hash": O.sha(key), "status": "linked"}, {"_id": 0}
    )
    if not link:
        if key and _not_home_session(key, home):
            raise ApiError(*NOT_FOUND)
        raise ApiError(*REVOKED)
    user = await db.users.find_one({"id": link["user_id"], "company_id": home}, {"_id": 0, **HIDDEN})
    co = await db.companies.find_one({"id": home}, {"_id": 0, "status": 1, "name": 1, "company_code": 1})
    why = ("suspended" if (co or {}).get("status") == "Suspended" or home in cs.SUSPENDED
           else "deactivated" if not user or not user.get("is_active")
           else "no_permission" if O.PERM not in (eff := await access_of(user))["permissions"] else None)  # fmt: skip
    if why:
        await O.end(link, why, None, "ownerapp.key_refused", client_ip(request), reason=O.ENDED[why])
        raise ApiError(*REVOKED)
    _apply_perms(user, eff)  # OA2: the person's own website rights, read fresh (as the Powerful VIEW gate does)
    return link, user, co, eff


class LinkIn(StrictModel):
    """LE1 REQ-1809/1810: company code + EMAIL or PHONE (exactly one) + PIN; the APK v2 phone body is unchanged."""

    company_code: str = Field(max_length=12)
    email: str | None = Field(None, max_length=254)
    phone: str | None = Field(None, max_length=20)
    pin: str = Field(max_length=12)
    device_id: str = Field(min_length=8, max_length=128)
    device_name: str = Field(min_length=1, max_length=60)

    @model_validator(mode="after")
    def _one_identifier(self):
        if bool((self.email or "").strip()) == bool((self.phone or "").strip()):
            raise ValueError("Send your email or your phone number (one of them)")
        return self


def _mask_phone(phone: str | None) -> str:
    return f"{phone[:2]}••••••{phone[-2:]}" if phone else "—"


def _who_asks(home: str, body: LinkIn) -> tuple[dict | None, str, str]:
    """LE1 REQ-1806: the user query, how the person identified and the identifier the card/history show (never the PIN).
    Email: trimmed, case-insensitive (users.email is stored lowercase), this company only, never a phone-login placeholder."""
    if (body.email or "").strip():
        email = body.email.strip().lower()
        q = None if email.endswith(S.PLACEHOLDER_DOMAIN) else {"company_id": home, "email": email}
        return q, "email", email
    phone = S.norm_phone(body.phone)
    return (phone and {"company_id": home, "pin_phone": phone}), "phone", _mask_phone(phone)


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
    q, via, ident = _who_asks(home, body)
    if c and c["id"] != home:
        if via == "phone":
            raise ApiError(*NOT_FOUND)  # 12.2.3 phone body: unchanged (REQ-1809)
        c = None  # LE1 REQ-1807: by email, another company's code is just one more wrong part
    wrong = WRONG_EMAIL if via == "email" else WRONG
    user = c and q and await db.users.find_one(q, {"_id": 0})
    if not user or not user.get("is_active") or user.get("pin_temp") or not user.get("pin_hash"):
        await S.averify_pin(body.pin, None)  # the same work as a real check, so the answer time says nothing
        raise ApiError(*wrong)
    probe = {"id": "-", "person": user.get("name") or "", "device_name": body.device_name,
             "device_id": body.device_id, "company_id": home, "user_id": user["id"], "identified_by": via, "identifier": ident}  # fmt: skip
    got = await S.pin_check(user, body.pin, ip)
    if got != "ok":
        await O.history(
            None, "ownerapp.link_refused", probe, ip, reason="locked" if got.startswith("pin_locked") else "wrong PIN"
        )
        raise ApiError(423, S.LOCKED, "PIN_LOCKED") if got.startswith("pin_locked") else ApiError(*wrong)
    eff = await access_of(user)
    if O.PERM not in eff["permissions"]:
        await O.history(None, "ownerapp.link_refused", probe, ip, reason="no Owner app access")
        raise ApiError(*wrong)
    await O.expire_old(home, user["id"])
    mine = {"company_id": home, "user_id": user["id"]}
    if await db.owner_app_links.count_documents(mine | {"status": "pending"}) >= O.MAX_PENDING:
        raise ApiError(409, "You already have 3 phones waiting for the Owner's approval", "TOO_MANY_PENDING")
    if await db.owner_app_links.count_documents(mine | {"status": {"$in": list(O.LIVE)}}) >= O.MAX_LINKED:
        raise ApiError(409, "You already have 3 linked phones — unlink one first", "TOO_MANY_LINKED")
    poll = O.new_secret()
    link = O.new_link(c, user, role_of(user, eff), body.device_id, body.device_name.strip(), poll, ip) | {
        "identified_by": via,
        "identifier": ident,
    }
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
            loadshed.mark_good(key)  # r5: a key just issued is never queued behind unverified tokens on this process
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
    return {"locked": d[0]["company_id"] in cs.LOCKED}  # EL1 REQ-1375


@router.get("/me")
async def me(d=Depends(device)):
    _, user = d
    co = user["company"]
    return {
        "name": user.get("name"),
        "role": user["role_label"],
        "company": {"name": co.get("name"), "code": co.get("company_code")},
        "rights": sorted(
            web_user(user)["permissions"]
        ),  # AT2 REQ-1733: the website's own list, as every app route reads it
        "user_id": user["id"],  # AT3: the app greys out Approve on the person's own waiver request, as the website does
    }


# ---------- OA2: catalog, reports, health, unlock ----------
def web_user(user: dict) -> dict:
    """The person exactly as the website's get_current_user + Powerful VIEW gate see them (rights read fresh)."""
    return {k: v for k, v in user.items() if k not in ("company", "role_label")}


async def reader(request: Request, _turn=Depends(turn)) -> tuple[dict, dict]:
    """REQ-1163: 120 report calls a minute per device key → 429 SLOW_DOWN with Retry-After."""
    d, (n, retry) = await _lane(request, ("ownerapp-reports", 60))
    if n > 120:
        raise ApiError(429, "Too many report calls — wait a moment", "SLOW_DOWN", {"retry_after": retry})
    return d


@router.get("/health")
async def health():
    """REQ-1165: no key, no business data."""
    return JSONResponse({"ok": True, "server_time": datetime.now(UTC).isoformat(), "min_app_version": OR.MIN_APP_VERSION},
                        headers=NO_STORE)  # fmt: skip


@router.get("/catalog")
async def catalog(d=Depends(reader)):
    """REQ-1154: the live reports this person may open, their filters with the full company lists, and levels."""
    _, user = d
    wu, co = web_user(user), user["company"]
    opts = await options(wu)
    reps = [{k: r[k] for k in ("id", "code", "name", "section", "meaning", "filters", "dates", "levels")}
            | {"headline": await headline(c, wu, opts)}
            for c, r in OR.registry().items() if allowed(wu, c)]  # fmt: skip
    return {"company": {"name": co.get("name"), "code": co.get("company_code")},
            "person": {"name": user.get("name"), "p5": B.sees_p5(wu)}, "reports": reps,
            "options": opts, "as_of": clock.today().isoformat()}  # fmt: skip


@router.get("/reports/{id}")
async def report(request: Request, id: str, d=Depends(reader)):
    """REQ-1155…1161: the website engine's answer for this person, in the contract shape, one page at a time."""
    link, user = d
    code, wu = OR.code_of(id), web_user(user)
    if not allowed(wu, code):
        raise ApiError(403, "You do not have access to this report", "NOT_ALLOWED")
    fd, level, offset, size = OR.parse(code, list(request.query_params.multi_items()), await options(wu))
    out = await page_bytes(code, wu, fd, level, offset, size, link["id"])
    await viewed(link, user, code, fd, client_ip(request))
    return Response(out, media_type="application/json")


@router.get("/reports/{id}/drill")
async def drill(id: str, d: str, cursor: str | None = None, dev=Depends(reader)):
    """OA-DR REQ-1397…1400: the rows behind one figure — the website's own drill (POST /api/powerful/…/drill) for this
    person, the token's figure and filters, in pages ≤ 100 KB. A token of another link, report or company → 422."""
    link, user = dev
    code, wu = OR.code_of(id), web_user(user)
    if code not in DR.DRILLS:
        raise ApiError(404, "This report has no drill", "REPORT_NOT_FOUND")
    if not allowed(wu, code):
        raise ApiError(403, "You do not have access to this report", "NOT_ALLOWED")
    fd, by, did = DR.read(JWT_SECRET, d, link["id"], wu["company_id"], code, clock.today().isoformat())
    offset, _ = OR.cursor_offset(cursor, "drill")
    p = await drill_rows(code, wu, fd, by, did)
    if offset > len(p["rows"]):
        raise OR.bad("This page cursor is not valid for these filters — start again")
    return Response(p5_json_bytes(orjson.dumps(DR.page(p, offset, OR.MAX_SIZE))), media_type="application/json")


async def drill_rows(code: str, wu: dict, fd: dict, by: str, did) -> dict:
    """The website drill's rows, cached ≤ 180 s like prepared(): per company + rights (P5 rule, project scope, every
    permission) + figure + filters + day (+ the data stamp), never across those; a miss is built inside the cold cap."""

    async def make():
        body = PW.DrillBody(filters=PW.Filters(**fd), by=by, id=did)
        async with cold_slot():
            BUILDS["engine"] += 1
            out = await PW.drill_section(OR.LIVE[code], code, body, wu)
        out = await DR.with_booking_ids(out, wu["company_id"])  # BKA3d: the app opens the row's booking
        return await asyncio.to_thread(DR.prepare, out)

    fig = json.dumps([by, did])
    key = "oadr:" + PW._key(code, wu, fd, clock.today().isoformat(), f":{OR.rules(wu)}:{fig}")
    return await ttlcache.cached(key, OR.MAX_AGE, make, local=True)


# ---------- OA-BK: books (the website's own PDF / XLSX builders, job store and limits) ----------
_BOOKS: list = []


def book_registry() -> list[dict]:
    """Every contract report's name, filters and dates (tools.owner_app_docs.registry: the contract's own list)."""
    if not _BOOKS:
        from tools.owner_app_docs import registry as reg

        _BOOKS.extend(r | {"name": p5(r["name"])} for r in reg())  # named as GET /catalog names them
    return _BOOKS


class BookIn(StrictModel):
    kind: str = Field(max_length=20)
    format: str = Field(max_length=8)
    filters: dict = Field(default_factory=dict)


@router.get("/books/kinds")
async def book_kinds(d=Depends(reader)):
    """REQ-1471: the books this person may make on the website (CASH-DAY has no website file: never offered)."""
    _, user = d
    return {"kinds": BKS.kinds(web_user(user), book_registry()), "as_of": clock.today().isoformat()}


@router.get("/books/{id}")
async def book_status(id: str, d=Depends(reader)):
    link, _ = d
    j = await BKS.mine(id, link)
    if not j:
        raise ApiError(*NOT_FOUND)
    return JSONResponse(BKS.status(j), headers=NO_STORE)


@router.get("/books/{id}/file")
async def book_file(id: str, d=Depends(reader)):
    """REQ-1474/1475: only the phone link + company that made it, while the website keeps it (24 h); else 404."""
    link, _ = d
    j = await BKS.mine(id, link)
    data = j and await BKS.file_bytes(j)
    if not data:
        raise ApiError(*NOT_FOUND)
    media = PW.MEDIA[j["format"]]
    name = re.sub(r"[^A-Za-z0-9._-]", "-", j.get("filename") or f"book.{j['format']}")
    return Response(
        data,
        media_type=media,
        headers={
            "Content-Disposition": f'attachment; filename="{name}"',
            "Access-Control-Expose-Headers": "Content-Disposition",
        }
        | NO_STORE,
    )


_LOGGED: dict = {}  # (link, report + filters) → when this process last saw its "viewed" row


async def options(wu: dict) -> dict:
    """The full company lists of every filter kind: exactly the website's own Powerful filter lists for this person."""

    async def make():
        m = await PW.meta(wu)
        if allowed(wu, "UNI-BOOK"):  # the universal book's own lists (its filter panel)
            m |= {k: v for k, v in (await UR.meta(wu))["options"].items() if k in ("plans", "methods")}
        if allowed(wu, "HISTORY"):  # the history screen's own lists (GET /api/history/options)
            m |= {k: v for k, v in (await HR.options(wu)).items() if k in ("people", "modules", "kinds")}
        return {k: [OR.opt(k, v) for v in m.get(k) or []] for k in OR.OPTION_KINDS}

    return await ttlcache.cached(f"oa2opt:{wu['company_id']}:{wu['id']}:{OR.rules(wu)}", OR.MAX_AGE, make, local=True)


def allowed(wu: dict, code: str) -> bool:
    """The website's own gate of each report's engine (OA3a: the universal book's require_any)."""
    if code == "CASH-DAY":  # the P5 day book: the website has no Account-only view of it, so P5 rights are needed too
        return "finance.roznamcha.view" in wu["permissions"] and B.sees_p5(wu)
    if code == "HISTORY":
        return "admin.history.view" in wu["permissions"]
    if code == "UNI-BOOK":  # the universal book has no Account-only view either: P5 rights are needed too
        return may_open(wu, "universal") and B.sees_p5(wu)
    return may_open(wu, code)


async def _universal(wu: dict, fd: dict) -> dict:
    return await UR.run(UR.Sel(filters=fd), wu)  # POST /api/universal/run, every chapter


async def _day_book(wu: dict, fd: dict) -> dict:
    # GET /api/roznamcha/range needs both dates; the Roznamcha screen opens on today. BADF1: one date alone is that
    # one day (a lone "To" before today was today→To, a descending range → 422 BAD_FILTER)
    one = fd.get("date_from") or fd.get("date_to")
    d1, d2 = (date.fromisoformat(fd.get(k) or one) if one else clock.today() for k in ("date_from", "date_to"))
    return await RZ.day_book_range(d1, d2, wu)


async def _history(wu: dict, fd: dict) -> dict:
    """GET /api/history (newest first), one website page (its own limit, 100 rows) per answer; the app's cursor carries
    the website's next_cursor, so the pages follow the website's own order (REQ-1335)."""
    one = {k: fd.get(k) or [] for k in ("projects", "towers")}
    if any(len(v) > 1 for v in one.values()):
        raise OR.bad("History takes one project and one tower at a time")
    csv = {k: ",".join(fd[k]) for k in ("people", "modules", "kinds") if fd.get(k)}
    f = HR._filters(**csv, project_id=next(iter(one["projects"]), None), tower_id=next(iter(one["towers"]), None),
                    date_from=fd.get("date_from"), date_to=fd.get("date_to"))  # fmt: skip
    return await HR.list_history(f=f, cursor=fd.get("after"), limit=HR.H.LIMIT_MAX, archive=None, user=wu)


# OA3a: website engines that are not Powerful (their answer is already public)
ENGINES = {"UNI-BOOK": _universal, "CASH-DAY": _day_book, "HISTORY": _history}


async def build(code: str, wu: dict, fd: dict) -> dict:
    """SAME ENGINE: the website's own answer for this person and these filters (Powerful _run + _public, or the
    report's own website handler), reshaped. r1: the reshaping runs in the threadpool, off the event loop (REQ-1185)."""
    B.RECOMPUTED.set([0, 0])
    try:
        own = code in ENGINES
        out = await (ENGINES[code](wu, fd) if own else PW._run(code, wu, PW.Filters(**fd), OR.LIVE[code]))
    except ApiError as e:
        if e.status_code == 422:
            raise OR.bad(str(e.detail)) from None
        raise
    return await asyncio.to_thread(lambda: OR.shape(code, out if own else PW._public(out)))


async def website_fresh(code: str, wu: dict, fd: dict) -> bool:
    """REQ-1187: the website's own answer for the same company + person rules + filters + day + data stamp is in this
    process (or being built): PW._run returns or joins it, so no cold slot is needed."""
    key = f"{PW._key(code, wu, PW.Filters(**fd).model_dump(), clock.today().isoformat())}|{await ttlcache.data_stamp()}"
    return ttlcache.get(key) is not None or key in ttlcache._inflight


async def cold_build(code: str, wu: dict, fd: dict) -> dict:
    if code not in ENGINES and await website_fresh(code, wu, fd):
        BUILDS["reused"] += 1
        return await build(code, wu, fd)
    async with cold_slot():  # REQ-1188: stale or absent → the same website engine, inside the cap
        BUILDS["engine"] += 1
        return await build(code, wu, fd)


def _prepared_key(code: str, wu: dict, fd: dict) -> str:
    return "oa2s:" + PW._key(code, wu, fd, clock.today().isoformat(), "" if code not in ENGINES else ":" + OR.rules(wu))


async def prepared(code: str, wu: dict, fd: dict) -> dict:
    """The answer split for paging, once per website-engine key (company + P5 rule + project scope + filters + day:
    exactly what the website's own report cache shares) and the data stamp, never across those."""
    return await ttlcache.cached(_prepared_key(code, wu, fd), OR.MAX_AGE, lambda: cold_build(code, wu, fd), local=True)


# OA-HL (REQ-1421/1422): each report's headline figure (the README §3 home cards) and its unit
HEADLINE = {
    "FIN-1": ("totals.due", "money_paise"),
    "FIN-2": ("totals.collected", "money_paise"),
    "FIN-3": ("totals.overdue", "money_paise"),
    "CUS-1": ("totals.due", "money_paise"),
    "INV-1": ("totals.available", "count"),
    "PRJ-1": ("totals.sold_pct", "percent"),
    "SAL-1": ("totals.this_month", "count"),
    "UNI-BOOK": ("sections.money.total", "money_paise"),
    "CASH-DAY": ("closing_cash_paise", "money_paise"),
}  # fmt: skip — HISTORY has no single figure: null


async def headline(code: str, wu: dict, opts: dict) -> dict | None:
    """The figure from this person's already-warm report answer (all data, the report's default dates) — the same
    cache the report call reads, keyed by this person's rights. Never builds, never writes History; cold → None."""
    if code not in HEADLINE:
        return None
    fd = OR.parse(code, [], opts)[0]
    p = ttlcache.get(f"{_prepared_key(code, wu, fd)}|{await ttlcache.data_stamp()}")
    v = OR._get(p["head"], HEADLINE[code][0]) if p else None
    return None if v is None else {"key": HEADLINE[code][0], "value": v, "unit": HEADLINE[code][1]}


async def page_bytes(code: str, wu: dict, fd: dict, level: str, offset: int, size: int, link_id: str = "") -> bytes:
    """REQ-1162: the page as JSON bytes, cached ≤ 180 s per company + person (+ rights) + report + filters + page and
    the data stamp (a business write gives a fresh one at once); never shared across companies or people."""
    p = await prepared(code, wu, fd)
    sign = DR.Signer(JWT_SECRET, link_id, wu["company_id"], code, fd, clock.today().isoformat(), p["t"])
    flat, end = OR._window(code, p, level, offset, size, DR.row_extra(code, sign))

    def body() -> bytes:  # OA-DR: every drillable figure of this page carries its token (REQ-1396)
        return p5_json_bytes(orjson.dumps(DR.tag(code, OR._data(code, p, level, flat, offset, end), sign)))

    async def render():  # r1: off the event loop (REQ-1185)
        return await asyncio.to_thread(body)

    fk = json.dumps(fd, sort_keys=True)
    key = f"oa2:{wu['company_id']}:{wu['id']}:{link_id}:{OR.rules(wu)}:{code}:{fk}:{level}:{offset}:{size}:{p['t']}"
    data = await ttlcache.cached(key, OR.MAX_AGE, render, local=True)
    env = p5_json_bytes(orjson.dumps(OR._envelope(code, p, fd, level, offset, end, len(flat))))
    return env[:-1] + b',"data":' + data + b"}"


VIEWED = "report.ownerapp.viewed"  # report.* = a read: it never moves the data stamp, so no website cache is dropped


async def viewed(link: dict, user: dict, code: str, fd: dict, ip: str):
    """REQ-1168: one Global History row per read; the same report + filters on this phone again within 3 minutes (any
    level or page) folds into that row, so paging and switching back and forth stay one row."""
    fold, now = f"{code}|{json.dumps(fd, sort_keys=True)}", time.monotonic()
    if now - _LOGGED.get((link["id"], fold), -1e9) < OR.MAX_AGE:  # this process wrote it within 3 minutes: no DB trip
        return
    since = (datetime.now(UTC) - timedelta(seconds=OR.MAX_AGE)).isoformat()
    seen = {"company_id": link["company_id"], "entity_type": "owner_app_link", "entity_id": link["id"],
            "created_at": {"$gte": since}, "action": VIEWED, "after.fold": fold}  # fmt: skip
    if len(_LOGGED) > 5000:
        _LOGGED.clear()
    _LOGGED[(link["id"], fold)] = now
    if await db.audit_logs.find_one(seen, {"_id": 1}):  # another process wrote it
        return
    after = {"title": f"Owner app report viewed · {code}", "person": link["person"], "device": link["device_name"],
             "device_id_last4": O.tail(link["device_id"]), "report": code, "filters": OR.summary(fd), "fold": fold}  # fmt: skip
    await write_audit({"id": user["id"], "name": user.get("name"), "company_id": link["company_id"]}, VIEWED,
                      "owner_app_link", link["id"], after=after, ip=ip, company_id=link["company_id"])  # fmt: skip


class UnlockIn(StrictModel):
    pin: str = Field(max_length=12)


@router.post("/unlock")
async def unlock(body: UnlockIn, request: Request, d=Depends(device)):
    """REQ-1167: the person's own B3 PIN through staff_auth.pin_check, with its lockout. Wrong or locked → ok false."""
    link, user = d
    me = await db.users.find_one({"id": user["id"], "company_id": link["company_id"]}, {"_id": 0})
    ip, ten = client_ip(request), len(body.pin) == 10
    got = "pin_wrong" if ten else await S.pin_check(me, body.pin, ip) if me.get("pin_hash") else "pin_wrong"
    if got != "ok":  # EL1: the app PIN entry is also a sign-in place (the same 6/10 rule)
        el = await EL.attempt(link["company_id"], body.pin, ip, link["device_id"], ten, "owner app")
        if el and not ten:
            await db.users.update_one({"id": me["id"], "pin_failed": {"$gt": 0}}, {"$inc": {"pin_failed": -1}})
        if el == "locked":
            raise ApiError(*EL.LOCKED)
        if el == "unlocked":
            return JSONResponse({"ok": False, "unlocked": True}, headers=NO_STORE)
    elif link["company_id"] in cs.LOCKED:
        raise ApiError(*EL.LOCKED)
    else:  # BKA3c: the PIN stamp a booking create consumes (≤ 120 s, once; owner_app_bookings.consume_pin)
        await db.owner_app_links.update_one({"id": link["id"], "company_id": link["company_id"]},
                                            {"$set": {"pin_ok_at": datetime.now(UTC)}})  # fmt: skip
    action = "auth.ownerapp.unlock" if got == "ok" else "auth.ownerapp.unlock_refused"
    after = {"title": "Owner app unlocked" if got == "ok" else "Owner app unlock refused", "person": link["person"],
             "device": link["device_name"], "device_id_last4": O.tail(link["device_id"])}  # fmt: skip
    await write_audit({"id": user["id"], "name": user.get("name"), "company_id": link["company_id"]}, action,
                      "owner_app_link", link["id"], after=after, ip=client_ip(request), company_id=link["company_id"])  # fmt: skip
    return JSONResponse({"ok": got == "ok"}, headers=NO_STORE)


@router.post("/panic", include_in_schema=False)  # EL2: not in OpenAPI (the app contract has it)
async def panic(request: Request, d=Depends(device)):
    """EL1 REQ-1383: the app's Unlink-as-panic, for a linked Owner / Super Admin phone: lock the company, end this link."""
    link, user = d
    if not (S.is_owner(user) or S.is_super(user)):
        raise ApiError(403, "Only the Owner or a Super Admin can do this", "OWNER_OR_SUPER_ADMIN_ONLY")
    ip = client_ip(request)
    await EL.lock(link["company_id"], "owner app panic", ip, link["device_id"])
    await O.end(link, "revoked", {"id": user["id"], "name": user.get("name")}, "ownerapp.panic", ip, reason="panic")
    _AUTH.clear()
    return JSONResponse({"wipe": True}, headers=NO_STORE)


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


@admin.get("/report-health")
async def report_health(user: dict = Depends(boss)):
    """REQ-1166: every live owner-app report run as the Owner (no filters, fresh build of the app answer): ✓/✗, ms, error."""
    home = await _home()
    me = await db.users.find_one(
        {"company_id": home, "email": S.owner_email(), "is_active": True}, {"_id": 0, **HIDDEN}
    )
    if not me:
        raise ApiError(409, "The Owner's account was not found", "NO_OWNER")
    _apply_perms(me, await access_of(me))
    rows = []
    for code, r in OR.registry().items():
        t, row = time.perf_counter(), {"id": r["id"], "code": code, "name": r["name"], "ok": False, "error": None}
        try:
            p = await build(code, me, {})
            row |= {"ok": p["ok"], "rows": sum(len(v) for v in p["lists"].values())}
        except Exception as e:  # noqa: BLE001 — shown on the card, never raised
            row["error"] = getattr(e, "detail", None) or type(e).__name__
        rows.append(row | {"ms": round((time.perf_counter() - t) * 1000, 1)})
    return {"as_of": now_iso(), "reports": rows, "ok": all(x["ok"] for x in rows)}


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
