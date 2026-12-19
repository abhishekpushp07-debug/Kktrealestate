"""Phase K.7: load shedding. In-flight cap (API_MAX_INFLIGHT) with a pre-built 503 body; event-loop lag probe lowers the cap to 25% (floor 8).
Probes (/health, /api/health, /api/ready, /metrics) are never shed. Shed logs are throttled to one line per 5 s.
OA2-r4: owner-app calls (/api/owner-app/v1/*) run in their own bounded lane (OWNER_APP_MAX_INFLIGHT, OWNER_APP_MAX_PER_DEVICE; 25 %,
floor 2, when degraded) and get a pre-built 429 SLOW_DOWN when it is full; they never count against or take the website's cap.
OA2-r5: a key that passed the real auth recently (KNOWN-GOOD, hashes only) uses the lane as in r4; any other token gets at most
OWNER_APP_MAX_UNVERIFIED slots of it; a token whose auth just failed (KNOWN-BAD, hashes only, short TTL) gets a pre-built 401.
Both caches are bounded LRUs; admission is only a lane slot: the route's real auth still runs on every call."""

import asyncio
import hashlib
import json
import logging
import os
import time
from collections import OrderedDict

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

log = logging.getLogger("loadshed")
EXEMPT = ("/health", "/api/health", "/api/ready", "/metrics", "/api/metrics")
MAX_INFLIGHT = int(os.environ.get("API_MAX_INFLIGHT") or max(32, 64 * int(os.environ.get("WEB_CONCURRENCY") or "1")))
LAG_THRESHOLD_S = float(os.environ.get("API_LOOP_LAG_SHED_S") or "0.25")
STATE = {"inflight": 0, "shed_total": 0, "loop_lag_ms": 0.0, "degraded": False, "cap": MAX_INFLIGHT, "last_log": 0.0}
OA_PREFIX = "/api/owner-app/v1/"
OA_MAX = int(os.environ.get("OWNER_APP_MAX_INFLIGHT") or 16)
OA_PER_DEVICE = int(os.environ.get("OWNER_APP_MAX_PER_DEVICE") or 4)
OA_UNVERIFIED = int(os.environ.get("OWNER_APP_MAX_UNVERIFIED") or 2)
OA = {"inflight": 0, "slow_total": 0, "devices": {}, "unv_inflight": 0, "unv_slow_total": 0, "bad_total": 0}
GOOD: OrderedDict = OrderedDict()  # key hash -> expiry (monotonic)
BAD: OrderedDict = OrderedDict()
LINKED: set = set()  # hashes of the linked keys, from the DB every LINKED_REFRESH_S (routers.owner_app.lane_keys_loop)
GOOD_MAX, GOOD_TTL_S, BAD_MAX, BAD_TTL_S, LINKED_REFRESH_S = 4096, 600.0, 8192, 30.0, 15.0
_UNKEYED = ("/api/owner-app/v1/link", "/api/owner-app/v1/health")
_OA_MSG = "The owner app is busy — try again in a few seconds"
_REVOKED_BODY = json.dumps(
    {
        "detail": "This phone is not linked",
        "code": "LINK_REVOKED",
        "request_id": None,
        "error": {"code": "LINK_REVOKED", "message": "This phone is not linked", "details": [], "request_id": None},
    }
).encode()
_OA_BODY = json.dumps(
    {
        "detail": _OA_MSG,
        "code": "SLOW_DOWN",
        "request_id": None,
        "retry_after": 2,
        "error": {"code": "SLOW_DOWN", "message": _OA_MSG, "details": [{"retry_after": 2}], "request_id": None},
    }
).encode()
_OA_HEADERS = {"Retry-After": "2", "Cache-Control": "no-store"}
_OA_NO_STORE = {"Cache-Control": "no-store"}
_BODY = json.dumps(
    {
        "detail": "Server busy, retry shortly",
        "code": "OVERLOADED",
        "error": {"code": "OVERLOADED", "message": "Server busy, retry shortly"},
    }
).encode()


def current_cap() -> int:
    return max(8, MAX_INFLIGHT // 4) if STATE["degraded"] else MAX_INFLIGHT


def owner_cap() -> int:
    return max(2, OA_MAX // 4) if STATE["degraded"] else OA_MAX


def unverified_cap() -> int:
    return max(1, OA_UNVERIFIED // 4) if STATE["degraded"] else OA_UNVERIFIED


def key_hash(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()  # = services.owner_app.sha, so a link's key_hash drops its entry


def _put(cache: OrderedDict, kh: str, ttl: float, cap: int):
    cache[kh] = time.monotonic() + ttl
    cache.move_to_end(kh)
    while len(cache) > cap:
        cache.popitem(last=False)


def _live(cache: OrderedDict, kh: str) -> bool:
    exp = cache.get(kh)
    if exp is None:
        return False
    if exp > time.monotonic():
        return True
    cache.pop(kh, None)
    return False


def mark_good(key: str):
    """The route's real auth accepted this key (or just issued it)."""
    kh = key_hash(key)
    BAD.pop(kh, None)
    _put(GOOD, kh, GOOD_TTL_S, GOOD_MAX)


def mark_bad(key: str):
    """The route's real auth answered 401 LINK_REVOKED for this key."""
    kh = key_hash(key)
    GOOD.pop(kh, None)
    _put(BAD, kh, BAD_TTL_S, BAD_MAX)


def forget(kh: str | None):
    """REQ-1293: a link ended (unlink, revoke, lock, refusal): its key is known-good no more, at once."""
    if kh:
        GOOD.pop(kh, None)
        LINKED.discard(kh)


def set_linked(hashes: set):
    """The linked keys as the DB has them now: a real phone is known-good after a restart, on every worker and after the
    known-good TTL, even while never-repeating made-up tokens keep the unverified sub-lane full."""
    global LINKED
    LINKED = set(list(hashes)[:GOOD_MAX])


def _bearer(request) -> str:
    h = request.headers.get("authorization") or ""
    return h[7:].strip() if h.lower().startswith("bearer ") else ""


async def _owner_lane(request, call_next):
    """REQ-1282…1284 + r5 REQ-1289…1292: refusals are pre-built and come before any route, DB or auth work."""
    key = _bearer(request)
    kh = key_hash(key) if key else None
    if kh and request.url.path not in _UNKEYED and _live(BAD, kh):
        OA["bad_total"] += 1
        return Response(content=_REVOKED_BODY, status_code=401, media_type="application/json", headers=_OA_NO_STORE)
    good = bool(kh) and (kh in LINKED or _live(GOOD, kh))
    dev = kh or "ip:" + (request.client.host if request.client else "-")
    devs = OA["devices"]
    if OA["inflight"] >= owner_cap() or devs.get(dev, 0) >= OA_PER_DEVICE:
        OA["slow_total"] += 1
        return Response(content=_OA_BODY, status_code=429, media_type="application/json", headers=_OA_HEADERS)
    if not good and OA["unv_inflight"] >= unverified_cap():
        OA["slow_total"] += 1
        OA["unv_slow_total"] += 1
        return Response(content=_OA_BODY, status_code=429, media_type="application/json", headers=_OA_HEADERS)
    OA["inflight"] += 1
    OA["unv_inflight"] += not good
    devs[dev] = devs.get(dev, 0) + 1
    try:
        return await call_next(request)
    finally:
        OA["inflight"] -= 1
        OA["unv_inflight"] -= not good
        if devs[dev] <= 1:
            del devs[dev]
        else:
            devs[dev] -= 1


async def lag_probe(interval: float = 0.5):
    """Measures how late the loop wakes up; sustained lag above threshold marks the process degraded."""
    while True:
        t0 = time.perf_counter()
        await asyncio.sleep(interval)
        lag = time.perf_counter() - t0 - interval
        STATE["loop_lag_ms"] = round(max(0.0, lag) * 1000, 1)
        STATE["degraded"] = lag > LAG_THRESHOLD_S
        STATE["cap"] = current_cap()


class LoadShedMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        path = request.url.path
        if path.startswith(OA_PREFIX):
            return await _owner_lane(request, call_next)
        if path in EXEMPT or STATE.get("force_cap") is None and STATE["inflight"] < current_cap():
            pass
        elif STATE["inflight"] >= (STATE.get("force_cap") or current_cap()):
            STATE["shed_total"] += 1
            now = time.time()
            if now - STATE["last_log"] > 5:
                STATE["last_log"] = now
                log.warning(
                    "shedding: inflight=%s cap=%s degraded=%s shed_total=%s",
                    STATE["inflight"],
                    current_cap(),
                    STATE["degraded"],
                    STATE["shed_total"],
                )
            return Response(content=_BODY, status_code=503, media_type="application/json", headers={"Retry-After": "2"})
        STATE["inflight"] += 1
        try:
            return await call_next(request)
        finally:
            STATE["inflight"] -= 1


def snapshot() -> dict:
    return {
        "inflight": STATE["inflight"],
        "cap": current_cap(),
        "max_inflight": MAX_INFLIGHT,
        "degraded": STATE["degraded"],
        "loop_lag_ms": STATE["loop_lag_ms"],
        "shed_total": STATE["shed_total"],
        "owner_lane": {
            "inflight": OA["inflight"],
            "cap": owner_cap(),
            "max_inflight": OA_MAX,
            "per_device": OA_PER_DEVICE,
            "slow_total": OA["slow_total"],
            "unverified": {"inflight": OA["unv_inflight"], "cap": unverified_cap(), "slow_total": OA["unv_slow_total"]},
            "known_good": len(GOOD),
            "linked_keys": len(LINKED),
            "known_bad": len(BAD),
            "bad_total": OA["bad_total"],
        },
    }
