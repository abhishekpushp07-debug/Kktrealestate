import logging
import os
import time
from contextvars import ContextVar
from datetime import UTC, datetime, timedelta

import jwt
from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from core.errors import ApiError
from core.types import now_iso
from db import db

logger = logging.getLogger("kkt.deps")

bearer = HTTPBearer(auto_error=False)

JWT_SECRET = os.environ["JWT_SECRET"]
JWT_ALG = os.environ.get("JWT_ALGORITHM", "HS256")
ACCESS_MINUTES = int(os.environ.get("ACCESS_TOKEN_MINUTES") or "15")
PERM_TTL = 30
_perm_cache: dict[str, tuple[float, int, dict]] = {}
_roles_version: dict = {}  # MC1d: per company — company → {"value", "checked"}


def create_access_token(user: dict, token_type: str = "access", minutes: int | None = None) -> str:
    now = datetime.now(UTC)
    payload = {
        "sub": user["id"],
        "cid": user["company_id"],
        "type": token_type,
        "aud": "erp",
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=minutes or ACCESS_MINUTES)).timestamp()),
    }
    if user.get("session_epoch"):  # B3-r1: only users whose sessions were ended carry an epoch
        payload["sep"] = user["session_epoch"]
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALG)


async def _current_roles_version(fresh: bool = False) -> int:
    now = time.time()
    rv = _roles_version.setdefault(
        __import__("core.company_scope", fromlist=["x"]).COMPANY.get(), {"value": -1, "checked": 0.0}
    )
    if fresh or now - rv["checked"] > 2:  # R1: fresh = read now (P5-sensitive surfaces)
        doc = await db.settings.find_one({"key": "roles_version"}, {"_id": 0, "value": 1})
        rv["value"] = doc["value"] if doc else 0
        rv["checked"] = now
    return rv["value"]


async def _resolve_role(role_id: str) -> dict:
    rv = await _current_roles_version()
    hit = _perm_cache.get(role_id)
    if hit and hit[0] > time.time() and hit[1] == rv:
        return hit[2]
    role = await db.roles.find_one({"id": role_id}, {"_id": 0, "permissions": 1, "name": 1}) or {
        "permissions": [],
        "name": None,
    }
    _perm_cache[role_id] = (time.time() + PERM_TTL, rv, role)
    return role


REPORT_GRANT: ContextVar[tuple] = ContextVar(
    "report_grant", default=()
)  # B1b: set only around an in-process report build


def _apply_perms(user: dict, eff: dict):
    user["permissions"] = set(eff["permissions"]) | set(REPORT_GRANT.get())
    user["role_name"] = eff["role_names"][0] if eff["role_names"] else None
    user["role_names"] = eff["role_names"]
    user["role_ids"] = eff["role_ids"]
    user["is_super_admin"] = eff["is_super"]


async def fresh_permissions(user: dict) -> dict:
    """R1: re-check the role version now (not up to 2 s late) — a role change reaches the very next request."""
    from services import rbac

    _apply_perms(user, await rbac.resolve(user, await _current_roles_version(fresh=True), now_iso()))
    return user


def access_payload(creds: HTTPAuthorizationCredentials | None) -> dict:
    """A valid ERP access token's claims; 409 LOCKED for a locked company (no DB trip)."""
    if creds is None or creds.scheme.lower() != "bearer":
        raise ApiError(401, "Not authenticated", "UNAUTHENTICATED")
    try:
        payload = jwt.decode(
            creds.credentials, JWT_SECRET, algorithms=[JWT_ALG], leeway=30, options={"verify_aud": False}
        )
        if payload.get("aud") not in (None, "erp"):
            raise ApiError(401, "Token not valid for ERP", "INVALID_AUDIENCE")
    except jwt.ExpiredSignatureError:
        raise ApiError(401, "Access token expired", "TOKEN_EXPIRED")
    except jwt.PyJWTError:
        raise ApiError(401, "Invalid token", "INVALID_TOKEN")
    if payload.get("type") != "access":
        raise ApiError(401, "Invalid token type", "INVALID_TOKEN")
    __import__("core.company_scope", fromlist=["x"]).set_company(payload.get("cid"))  # MC1: the signed-in company
    if payload.get("cid") in __import__("core.company_scope", fromlist=["x"]).LOCKED:  # EL1 REQ-1374: no DB trip
        raise ApiError(409, "Locked", "LOCKED")
    return payload


def access_claims(creds: HTTPAuthorizationCredentials | None = Depends(bearer)) -> dict:
    """EL2 lock-pulse: a signed-in token, checked without any DB read."""
    return access_payload(creds)


async def get_current_user(request: Request, creds: HTTPAuthorizationCredentials | None = Depends(bearer)) -> dict:
    payload = access_payload(creds)
    user = await db.users.find_one(
        {"id": payload["sub"]}, {"_id": 0, "password_hash": 0, "mfa_secret": 0, "password_history": 0, "pin_hash": 0}
    )
    if not user or not user.get("is_active", False):
        raise ApiError(401, "User inactive or not found", "USER_INACTIVE")
    if user.get("company_id") in __import__("core.company_scope", fromlist=["x"]).SUSPENDED:  # MC2: no DB trip
        raise ApiError(401, "This company is suspended — contact BillPe support", "COMPANY_SUSPENDED")
    if user.get("company_id") in __import__("core.company_scope", fromlist=["x"]).RESETTING:  # LR1 REQ-1885
        if not __import__("services.staff_auth", fromlist=["x"]).is_owner(user):
            raise ApiError(409, "Launch reset in progress — back in a few minutes", "LAUNCH_RESET")
    if (user.get("session_epoch") or 0) > (payload.get("sep") or 0):  # B3-r1: Set PIN / Change PIN ended this session
        raise ApiError(401, "Your session ended — sign in again", "SESSION_ENDED")
    from services import first_launch, platform, rbac

    if first_launch.login_refused(user.get("email")):  # copied preview sessions die with the lockdown
        raise ApiError(401, first_launch.REFUSED, "SETUP_IN_PROGRESS")
    if platform.is_platform_path(request.url.path) and not platform.is_platform_company(user):
        raise ApiError(403, "This is a BillPe platform control", "PLATFORM_ONLY")  # MC2 REQ-1026
    if request.url.path.startswith("/api/platform") and not platform.is_platform_owner(user):
        raise ApiError(403, "Only the BillPe Platform Owner can open this", "PLATFORM_OWNER_ONLY")  # REQ-1035

    eff = await rbac.resolve(user, await _current_roles_version(), now_iso())
    _apply_perms(user, eff)
    request.state.user_id = user["id"]
    if request.method in ("POST", "PATCH", "PUT", "DELETE"):
        await enforce_rate_limit(f"write:{user['id']}", 120, 60)
    __import__("storage").WHO.set(user.get("id"))  # 3S REQ-464: ledger "uploaded by"
    __import__("core.company_scope", fromlist=["x"]).set_company(user.get("company_id"))
    __import__("core.company_scope", fromlist=["x"]).HIDE_EL.set(not __import__("services.staff_auth", fromlist=["x"]).is_owner(user))  # fmt: skip
    __import__("supa").COMPANY.set(user.get("company_id"))  # 3SB: Supabase path {env}/{company}/…
    await _note_authenticated_host(request)
    return user


async def _note_authenticated_host(request: Request) -> None:
    """D4/D5: only a valid staff session can verify the site (Supabase) or add to the served-host record (demo guard)."""
    import supa
    from services.owner_bootstrap import note_served_host

    supa.note_host(request.headers.get("x-forwarded-host") or request.headers.get("host") or "", request.url.path)
    await note_served_host(request)


def require(permission: str):
    return require_any(permission)


def require_any(*permissions: str, fresh: bool = False):
    """Route guard: the user needs ANY of the listed specific codes. Codes are recorded on the dependency for registry auto-registration."""
    from permissions import canonical

    codes = [canonical(p) for p in permissions]

    async def dep(request: Request, user: dict = Depends(get_current_user)) -> dict:
        if fresh:  # R1: P5-sensitive surfaces see a role change on the very next request
            await fresh_permissions(user)
        if not any(c in user["permissions"] for c in codes):
            raise ApiError(
                403,
                f"Missing permission: {' or '.join(codes)}",
                "PERMISSION_DENIED",
                {"missing": codes[0], "any_of": codes},
            )
        request.state.perm_code = codes[0]
        request.state.perms = user["permissions"]
        return user

    dep.perm_code = codes[0]
    dep.perm_codes = codes
    return dep


_BYPASS_HDR: ContextVar[str | None] = ContextVar("rl_bypass", default=None)


def _bypass_active() -> bool:
    """Test-only: when LOGIN_RATE_LIMIT_BYPASS_TOKEN is set in the *process* env (never in .env) and the request carries it, skip limits."""
    tok = os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN")
    return bool(tok) and _BYPASS_HDR.get() == tok


def _proxy_bucket(bucket: str) -> bool:
    """A per-IP bucket whose IP is a Cloudflare / Google LB address means the hop count is wrong: skip that limit
    (per-account and per-company+phone locks still apply) and record a warning for System Health."""
    from core.client_ip import IP_STATS, is_proxy_ip

    parts = bucket.split(":")
    ip = next((":".join(parts[i:]) for i in range(1, len(parts)) if is_proxy_ip(":".join(parts[i:]))), None)
    if not ip:
        return False
    IP_STATS["proxy_skipped"] += 1
    IP_STATS["last_proxy_ip"], IP_STATS["last_proxy_at"] = ip, datetime.now(UTC).isoformat()
    logger.warning("client IP %s is a proxy address — per-IP limit %s skipped; check TRUSTED_PROXY_HOPS", ip, parts[0])
    return True


async def enforce_rate_limit(bucket: str, limit: int, window_s: int):
    """Multi-worker safe sliding window in Mongo (TTL-indexed)."""
    if bucket.split(":")[0] in ("login", "portal-login", "write", "portal-write", "public") and _bypass_active():
        return
    if _proxy_bucket(bucket):  # B3-r2 fail-safe: never one shared bucket for everyone behind a proxy hop
        return
    now = datetime.now(UTC)
    slot = int(now.timestamp() // window_s)
    doc = await db.rate_limits.find_one_and_update(
        {"bucket": bucket, "slot": slot},
        {"$inc": {"count": 1}, "$setOnInsert": {"expires_at": now + timedelta(seconds=window_s * 2)}},
        upsert=True,
        return_document=True,
    )
    if doc["count"] > limit:
        retry = window_s - int(now.timestamp() % window_s)
        raise ApiError(
            429,
            f"Rate limit exceeded ({limit}/{window_s}s). Retry in {retry}s.",
            "RATE_LIMITED",
            {"retry_after": retry},
        )


def has_full_scope(user: dict) -> bool:
    return "*" in (user.get("project_scope") or [])


def project_scope_filter(user: dict, field: str = "project_id") -> dict:
    if has_full_scope(user):
        return {}
    return {field: {"$in": user.get("project_scope") or []}}


def ensure_project_access(user: dict, project_id: str):
    if not has_full_scope(user) and project_id not in (user.get("project_scope") or []):
        raise ApiError(404, "Project not found", "NOT_FOUND")


async def require_idempotency_key(request: Request):
    """Payments must carry Idempotency-Key; checked before body validation so clients get a clear 428."""
    if not request.headers.get("idempotency-key"):
        raise ApiError(428, "Idempotency-Key header is required when posting payments", "IDEMPOTENCY_KEY_REQUIRED")


_LT_PIDS: dict[
    str, list[str]
] = {}  # company_id → load_test project ids (refreshed at startup, on project writes, and every 60 s)
_LT_AT: dict[str, float] = {}


async def refresh_loadtest_projects(company_id: str | None = None) -> None:
    import time as _t

    from db import db

    q = {"load_test": True, **({"company_id": company_id} if company_id else {})}
    seen = set()
    async for p in db.projects.find(q, {"_id": 0, "id": 1, "company_id": 1}):
        _LT_PIDS.setdefault(p["company_id"], [])
        if p["id"] not in _LT_PIDS[p["company_id"]]:
            _LT_PIDS[p["company_id"]].append(p["id"])
        seen.add(p["company_id"])
    for cid in [company_id] if company_id else list(_LT_PIDS):
        if cid not in seen:
            _LT_PIDS[cid] = []
        _LT_AT[cid] = _t.monotonic()


def report_scope_filter(user: dict, field: str = "project_id") -> dict:
    """Phase L: reports / dashboards / registers hide `load_test` projects unless one is asked for explicitly
    (callers overwrite `field` with the explicit id).
    """
    import asyncio
    import time as _t

    cid = user["company_id"]
    if _t.monotonic() - _LT_AT.get(cid, -1e9) > 60:
        _LT_AT[cid] = _t.monotonic()
        try:
            asyncio.get_running_loop().create_task(refresh_loadtest_projects(cid))
        except RuntimeError:
            pass
    pids = _LT_PIDS.get(cid) or []
    q = project_scope_filter(user, field)
    if not pids:
        return q
    if field in q:
        return {field: {"$in": [x for x in q[field]["$in"] if x not in pids]}}
    return {field: {"$nin": pids}}
