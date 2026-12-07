"""Phase K.7: load shedding. In-flight cap (API_MAX_INFLIGHT) with a pre-built 503 body; event-loop lag probe lowers the cap to 25% (floor 8).
Probes (/health, /api/health, /api/ready, /metrics) are never shed. Shed logs are throttled to one line per 5 s.
OA2-r4: owner-app calls (/api/owner-app/v1/*) run in their own bounded lane (OWNER_APP_MAX_INFLIGHT, OWNER_APP_MAX_PER_DEVICE; 25 %,
floor 2, when degraded) and get a pre-built 429 SLOW_DOWN when it is full; they never count against or take the website's cap."""

import asyncio
import json
import logging
import os
import time

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

log = logging.getLogger("loadshed")
EXEMPT = ("/health", "/api/health", "/api/ready", "/metrics", "/api/metrics")
MAX_INFLIGHT = int(os.environ.get("API_MAX_INFLIGHT", str(max(32, 64 * int(os.environ.get("WEB_CONCURRENCY", "1"))))))
LAG_THRESHOLD_S = float(os.environ.get("API_LOOP_LAG_SHED_S", "0.25"))
STATE = {"inflight": 0, "shed_total": 0, "loop_lag_ms": 0.0, "degraded": False, "cap": MAX_INFLIGHT, "last_log": 0.0}
OA_PREFIX = "/api/owner-app/v1/"
OA_MAX = int(os.environ.get("OWNER_APP_MAX_INFLIGHT") or 16)
OA_PER_DEVICE = int(os.environ.get("OWNER_APP_MAX_PER_DEVICE") or 4)
OA = {"inflight": 0, "slow_total": 0, "devices": {}}
_OA_MSG = "The owner app is busy — try again in a few seconds"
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


async def _owner_lane(request, call_next):
    """REQ-1282…1284: bounded lane + per-device limit; full → 429 SLOW_DOWN before any route, DB or auth work."""
    dev = request.headers.get("authorization") or "ip:" + (request.client.host if request.client else "-")
    devs = OA["devices"]
    if OA["inflight"] >= owner_cap() or devs.get(dev, 0) >= OA_PER_DEVICE:
        OA["slow_total"] += 1
        return Response(content=_OA_BODY, status_code=429, media_type="application/json", headers=_OA_HEADERS)
    OA["inflight"] += 1
    devs[dev] = devs.get(dev, 0) + 1
    try:
        return await call_next(request)
    finally:
        OA["inflight"] -= 1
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
        },
    }
