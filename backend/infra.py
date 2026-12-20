import asyncio
import gzip
import hashlib
import json
import logging
import os
import random
import re
import time
import uuid
from collections import defaultdict
from datetime import UTC, datetime, timedelta, timezone

import jwt
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse, Response

from core import timing as _timing
from core.jobs import JOBS, record_job, timed_job  # noqa: F401 — re-exported (server, routers.ops)
from db import db
from dbtiming import DB_MS
from deps import _BYPASS_HDR
from services import after_commit as _after_commit
from services import clock, ttlcache
from services.clock import REQ_CTX

logger = logging.getLogger("kkt.http")


class ETagMiddleware(BaseHTTPMiddleware):
    """Strong ETag (sha1 of body) on every JSON GET under /api; If-None-Match → 304. Skips streams/binary/already-tagged."""

    async def dispatch(self, request, call_next):
        response = await call_next(request)
        if (
            request.method != "GET"
            or not request.url.path.startswith("/api")
            or response.status_code != 200
            or "etag" in response.headers
        ):
            return response
        if not (response.headers.get("content-type") or "").startswith("application/json"):
            return response
        body = b"".join([chunk async for chunk in response.body_iterator])
        import hashlib

        tag = '"' + hashlib.sha1(body).hexdigest()[:32] + '"'
        headers = dict(response.headers)
        headers["ETag"] = tag
        headers.setdefault("Cache-Control", "private, no-cache")
        headers.pop("content-length", None)
        if request.headers.get("if-none-match") == tag:
            return Response(
                status_code=304, headers={k: v for k, v in headers.items() if k.lower() not in ("content-type",)}
            )
        return Response(content=body, status_code=200, media_type=response.media_type, headers=headers)


START_TIME = time.time()
MAX_BODY = 2 * 1024 * 1024
PART_BODY = 5 * 1024 * 1024 + 1024  # an upload part (5 MB, the part_size the server answers) + slack
# UPL1: the owner-app KYC part route gets the part limit too, matched exactly (the app PUTs part_size chunks)
APP_PART = re.compile(r"^/api/owner-app/v1/sales/customers/[^/]+/kyc/uploads/[^/]+/parts/\d+$")


def body_limit(path: str) -> int:
    """The early Content-Length cap for a path: upload parts 5 MB (website + owner-app KYC), everything else MAX_BODY."""
    if ("/api/uploads/" in path and "/parts/" in path) or APP_PART.match(path):
        return PART_BODY
    return MAX_BODY


BUCKETS = [50, 100, 300, 1000, 3000]
METRICS: dict[str, dict] = defaultdict(
    lambda: {"count": 0, "errors": 0, "total_ms": 0.0, "max_ms": 0.0, "buckets": {str(b): 0 for b in BUCKETS + ["inf"]}}
)

# ---- Ops ring buffer (rolling 15 min, in-process) + background job registry (Phase D5) ----
from collections import deque  # noqa: E402

LOG_SUCCESS_SAMPLE = float(os.environ.get("LOG_SUCCESS_SAMPLE") or 0.1)  # 5S S7: share of fast 2xx GETs logged
RING: deque = deque(maxlen=20000)  # (ts, route_group, status, ms, db_ms, rid, path, dbq)
SLOW: deque = deque(maxlen=50)
ERRORS: dict[str, int] = defaultdict(int)
_GROUPS = (
    ("GET /api/bootstrap", "bootstrap"),
    ("/api/dashboard", "dashboard"),
    ("/api/home", "dashboard"),
    ("/api/search", "search"),
    ("/api/reports", "reports"),
    ("/api/customers/", "customer_detail"),
    ("/api/bookings/", "booking_detail"),
    ("/api/payments", "payments"),
    ("/api/customers", "customers"),
    ("/api/bookings", "bookings"),
    ("/api/flats", "inventory"),
    ("/api/leads", "crm"),
    ("/api/site-visits", "crm"),
    ("/api/service-requests", "support"),
    ("/api/admin", "admin"),
    ("/api/auth", "auth"),
)


def route_group(method: str, path: str) -> str:
    key = f"{method} {path}"
    for prefix, g in _GROUPS:
        if key.startswith(prefix) or path.startswith(prefix):
            if g in ("customer_detail", "booking_detail") and path.rstrip("/").count("/") < 3:
                continue
            return g
    return "other"


def ops_snapshot(window_s: int = 900) -> dict:
    now = time.time()
    cutoff = now - window_s
    rows = [r for r in RING if r[0] >= cutoff]
    groups: dict[str, list] = defaultdict(list)
    for r in rows:
        groups[r[1]].append(r)

    def pct(xs, p):
        if not xs:
            return None
        xs = sorted(xs)
        return round(xs[min(len(xs) - 1, int(len(xs) * p))], 1)

    by_group = {}
    for g, rs in sorted(groups.items()):
        ms = [r[3] for r in rs]
        by_group[g] = {
            "count": len(rs),
            "rps": round(len(rs) / window_s, 2),
            "p50_ms": pct(ms, 0.5),
            "p95_ms": pct(ms, 0.95),
            "p99_ms": pct(ms, 0.99),
            "db_p95_ms": pct([r[4] for r in rs], 0.95),
            "avg_queries": round(sum(r[7] for r in rs) / len(rs), 1),
            "errors_5xx": sum(1 for r in rs if r[2] >= 500),
            "errors_4xx": sum(1 for r in rs if 400 <= r[2] < 500),
        }
    return {
        "window_s": window_s,
        "requests": len(rows),
        "rps": round(len(rows) / window_s, 2),
        "p50_ms": pct([r[3] for r in rows], 0.5),
        "p95_ms": pct([r[3] for r in rows], 0.95),
        "by_group": by_group,
        "slow": [
            {
                "at": datetime.fromtimestamp(r[0], timezone.utc).isoformat(),
                "path": r[6],
                "ms": round(r[3], 1),
                "status": r[2],
                "request_id": r[5],
            }
            for r in list(SLOW)[-20:]
        ][::-1],
        "errors_by_code": dict(ERRORS),
        "jobs": JOBS,
    }


_ID_SEG = re.compile(r"(?<=/)(?:[0-9a-fA-F-]{16,}|[A-Za-z0-9_-]*\d[A-Za-z0-9_.-]{5,}|\d+)(?=/|$)")


def route_template(request: Request) -> str:
    """MC3-r2: the matched route template (/api/files/{file_id}/download), else the path with id-like segments
    redacted — the ops ring and metrics never hold another company's record ids, query strings or tokens."""
    route = request.scope.get("route")
    return getattr(route, "path", None) or _ID_SEG.sub("{id}", request.url.path)


def _route_key(request: Request) -> str:
    return f"{request.method} {route_template(request)}"


REQUEST_TIMEOUT_S = float(os.environ.get("REQUEST_TIMEOUT_S") or "60")
LONG_JOB_PATHS = {"/api/admin/reseed"}  # wipe + full seed: cancelling it at 60 s would leave a half-wiped DB


def surfaces_enabled(request: Request | None = None) -> bool:
    """Public website + customer-portal APIs are parked (Phase C). PUBLIC_SURFACES_ENABLED=true re-enables them.
    Test-only: a request carrying the process-env LOGIN_RATE_LIMIT_BYPASS_TOKEN (never set in production) also sees them enabled,
    so the parked code stays fully exercised by the suite while the preview keeps surfaces off."""
    if os.environ.get("PUBLIC_SURFACES_ENABLED", "false").lower() in ("1", "true", "yes"):
        return True
    tok = os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN")
    return bool(tok) and request is not None and request.headers.get("x-rate-limit-bypass") == tok


def _err_json(status: int, code: str, msg: str, rid: str) -> JSONResponse:
    return JSONResponse(
        status_code=status,
        content={
            "detail": msg,
            "code": code,
            "request_id": rid,
            "error": {"code": code, "message": msg, "details": [], "request_id": rid},
        },
    )


def route_body_cap(path: str) -> tuple[int, int, str, str]:
    """The per-route body limit and its refusal: the early Content-Length cap and BodyCapMiddleware (DEP B3) share it."""
    if path.startswith("/api/projects/") and (path.endswith("/photos") or path.endswith("/cover")):
        return 15 * 1024 * 1024 + 64 * 1024, 422, "BAD_PHOTO", "Photo must be an image under 15 MB"  # REQ-183
    return body_limit(path), 413, "PAYLOAD_TOO_LARGE", "Request body too large (max 2 MB)"


RANGE_MAX_LEN = 100
_ONE_RANGE = re.compile(rb"bytes=(\d+-\d*|-\d+)")


def _many_ranges(scope) -> bool:
    """CVE-2025-62727 (Starlette < 0.49.1: many ranges cost quadratic CPU in FileResponse). Every route: one plain byte
    range ("bytes=a-b", "bytes=a-", "bytes=-n") passes untouched; 2+ ranges, > 100 chars or anything else is refused."""
    v = next((v for k, v in scope.get("headers") or [] if k == b"range"), None)
    return v is not None and (len(v) > RANGE_MAX_LEN or not _ONE_RANGE.fullmatch(v.strip()))


async def _refuse(scope, receive, send, status: int, code: str, msg: str):
    rid = (scope.get("state") or {}).get("request_id") or uuid.uuid4().hex[:16]
    r = _err_json(status, code, msg, rid)
    r.headers.update({**_SECURITY_HEADERS, "X-Request-ID": rid, "Connection": "close"})
    await r(scope, receive, send)


class BodyCapMiddleware:
    """DEP B3: counts the bytes actually received (Content-Length or chunked) and refuses past the route's limit, so
    no body is buffered beyond it: the refusal (the usual error JSON) goes out at once, the app then sees a disconnect
    and whatever it would still send is dropped."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http" and _many_ranges(scope):
            return await _refuse(scope, receive, send, 416, "RANGE_NOT_SATISFIABLE", "Only one byte range is supported")
        if scope["type"] != "http" or scope.get("method") in ("GET", "HEAD", "OPTIONS"):
            return await self.app(scope, receive, send)
        limit, status, code, msg = route_body_cap(scope.get("path") or "")
        seen, started, refused = 0, False, False

        async def capped():
            nonlocal seen, refused
            if refused:
                return {"type": "http.disconnect"}
            message = await receive()
            if message["type"] == "http.request":
                seen += len(message.get("body") or b"")
                if seen > limit and not started:
                    refused = True
                    await _refuse(scope, receive, send, status, code, msg)
                    return {"type": "http.disconnect"}
            return message

        async def guarded(message):
            nonlocal started
            if refused:
                return
            started = started or message["type"] == "http.response.start"
            await send(message)

        await self.app(scope, capped, guarded)


FORM_MAX_FILES = int(os.environ.get("FORM_MAX_FILES") or 20)
FORM_MAX_FIELDS = int(os.environ.get("FORM_MAX_FIELDS") or 100)
FORM_MAX_PART = int(os.environ.get("FORM_MAX_PART") or 1024 * 1024)  # a non-file field (Starlette's own default)


def limit_forms(app) -> int:
    """DEP B3 (GHSA-82w8): every form parse with explicit max_files / max_fields / max_part_size (FastAPI calls a bare
    request.form()); each body route's handler gets a Request whose form() carries our limits."""
    from fastapi.routing import APIRoute
    from starlette.routing import request_response

    class LimitedRequest(Request):
        def form(self, *, max_files=FORM_MAX_FILES, max_fields=FORM_MAX_FIELDS, max_part_size=FORM_MAX_PART):
            return super().form(max_files=max_files, max_fields=max_fields, max_part_size=max_part_size)

    n = 0
    for r in app.router.routes:
        if isinstance(r, APIRoute) and r.body_field is not None:
            handler = r.get_route_handler()

            async def limited(request, handler=handler):
                return await handler(LimitedRequest(request.scope, request.receive, request._send))

            r.app = request_response(limited)
            n += 1
    return n


_SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Strict-Transport-Security": "max-age=63072000; includeSubDomains",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
    "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'; base-uri 'none'",
}


def _reject_early(request: Request, rid: str) -> JSONResponse | None:
    """Surfaces-off 404 for public/portal, and the body-size cap (uploads parts get 5 MB, everything else MAX_BODY)."""
    path = request.url.path
    # project cover/photos are in-app images (banner, project hero), not the parked public website
    in_app_image = path.startswith("/api/public/project-cover/") or path.startswith("/api/public/project-photo/")
    if (
        not in_app_image
        and not surfaces_enabled(request)
        and (
            path.startswith("/api/public/") or path.startswith("/api/portal/") or path in ("/api/public", "/api/portal")
        )
    ):
        return _err_json(404, "NOT_FOUND", "Not found", rid)
    cl = request.headers.get("content-length")
    limit, status, code, msg = route_body_cap(path)
    if cl and cl.isdigit() and int(cl) > limit:
        return _err_json(status, code, msg, rid)
    return None


EL_PATHS = ("/api/emergency-lock", "/api/auth/lock-pulse", "/api/owner-app/v1/panic")


def _record_metrics(request: Request, response, ms: float, acc: list, rid: str) -> None:
    """Ring buffers, per-route histogram and the structured access log (API paths only)."""
    if request.method in ("POST", "PUT", "PATCH", "DELETE") and response.status_code < 400:
        ttlcache.invalidate(
            "list:"
        )  # any successful write drops first-page list caches (writes that bypass the event bus included)
    if request.url.path.startswith(EL_PATHS):  # EL2: never in the request metrics, slow sample or route lists
        return
    RING.append(
        (
            time.time(),
            route_group(request.method, request.url.path),
            response.status_code,
            ms,
            acc[0],
            rid,
            route_template(request),
            acc[1],
        )
    )
    if ms > 500:
        SLOW.append(RING[-1])
    if response.status_code >= 400:
        ERRORS[str(response.status_code)] += 1
    m = METRICS[_route_key(request)]
    m["count"] += 1
    m["total_ms"] += ms
    m["max_ms"] = max(m["max_ms"], ms)
    if response.status_code >= 500:
        m["errors"] += 1
    bucket = next((str(b) for b in BUCKETS if ms <= b), "inf")
    m["buckets"][bucket] += 1
    entry = {
        "request_id": rid,
        "method": request.method,
        "path": request.url.path,
        "status": response.status_code,
        "duration_ms": round(ms, 1),
        "user_id": getattr(request.state, "user_id", None),
    }
    if ms > 500:
        logger.warning(json.dumps({**entry, "slow": True}))
    elif response.status_code >= 400 or request.method != "GET" or random.random() < LOG_SUCCESS_SAMPLE:
        logger.info(json.dumps(entry))  # 5S S7 REQ-687: errors, slow and writes in full; fast successful reads sampled


class ObservabilityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        rid = request.headers.get("x-request-id") or uuid.uuid4().hex[:16]
        __import__("supa").SERVING["on"] = True  # R2: the host self-check now knows the process is listening
        _BYPASS_HDR.set(request.headers.get("x-rate-limit-bypass"))
        clock.set_as_of(
            request.headers.get("x-as-of")
            if clock.enabled()
            and request.headers.get("x-as-of")
            and request.headers.get("x-rate-limit-bypass") == os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN")
            else None
        )
        request.state.request_id = rid
        REQ_CTX.set({"request_id": rid, "user_agent": (request.headers.get("user-agent") or "")[:200]})
        __import__("services.ttlcache", fromlist=["REQ_STAMPS"]).REQ_STAMPS.set({} if request.method == "GET" else None)
        early = _reject_early(request, rid)
        if early is not None:
            return early
        t0 = time.perf_counter()
        acc = [0.0, 0]
        token = DB_MS.set(acc)
        spans = {}
        stoken = _timing.SPANS.set(spans)
        pending = {}
        ptoken = _after_commit.PENDING.set(pending)
        from services import duty as _duty

        _duty.INFLIGHT[0] += 1
        try:
            budget = (
                900.0
                if (
                    "/api/uploads/" in request.url.path
                    and ("/parts/" in request.url.path or request.url.path.endswith("/complete"))
                )
                or request.url.path in LONG_JOB_PATHS
                else REQUEST_TIMEOUT_S
            )
            response = await asyncio.wait_for(call_next(request), timeout=budget)
            await _after_commit.capture(
                pending
            )  # 3J: commit-time money rows of REQ-111 snapshots (before the response)
        except asyncio.TimeoutError:
            logger.error(json.dumps({"request_id": rid, "path": request.url.path, "error": "timeout"}))
            response = _err_json(504, "REQUEST_TIMEOUT", "Request timed out", rid)
        except Exception:
            logger.exception(json.dumps({"request_id": rid, "path": request.url.path, "error": "unhandled"}))
            response = _err_json(500, "INTERNAL_ERROR", "Internal server error", rid)
        finally:
            _duty.INFLIGHT[0] -= 1
            DB_MS.reset(token)
            _timing.SPANS.reset(stoken)
            _after_commit.PENDING.reset(ptoken)
            _after_commit.flush(pending)  # REQ-111: snapshots / auto documents run after the response
        ms = (time.perf_counter() - t0) * 1000
        response.headers["X-Request-ID"] = rid
        response.headers["X-Response-Time"] = f"{ms:.1f}ms"
        response.headers["Server-Timing"] = (
            f'total;dur={ms:.1f}, db;dur={acc[0]:.1f}, dbq;dur={acc[1]};desc="queries", app;dur={max(ms - acc[0], 0):.1f}'
            + _timing.header(spans)
        )
        response.headers.update(_SECURITY_HEADERS)
        if request.url.path.startswith("/api"):
            _record_metrics(request, response, ms, acc, rid)
        return response


OWNER_APP = "/api/owner-app/"


class IdempotencyMiddleware(BaseHTTPMiddleware):
    """Phase K durable idempotency: claim (owner, key) with route + body hash BEFORE the handler runs.
    in-progress duplicate: wait <=10 s then 409 IDEMPOTENCY_IN_PROGRESS; same key different body: 422
    IDEMPOTENCY_MISMATCH; different route: 422 IDEMPOTENCY_KEY_REUSED;
    replay: stored response + Idempotent-Replayed: true; one-time secrets stored redacted so replay is 409
    IDEMPOTENT_SECRET_REPLAY; claims abandoned after 60 s; TTL 24 h."""

    SECRET_KEYS = (
        "temp_password",
        "temporary_password",
        "api_key",
        "reset_token",
        "otp",
        "recovery_codes",
        "site_reports_url",
    )

    @staticmethod
    def _err(status, code, msg, headers=None):
        return JSONResponse(
            status_code=status,
            headers=headers or {},
            content={"detail": msg, "code": code, "error": {"code": code, "message": msg}},
        )

    async def _resolve_existing(self, owner: str, key: str, request, body_hash: str, now):
        """Claim already exists: replay / mismatch / reused / in-progress (wait ≤10 s, take over claims abandoned > 60 s). None = proceed."""
        deadline = time.time() + 10
        while True:
            existing = await db.idempotency_claims.find_one({"owner": owner, "key": key}, {"_id": 0})
            if not existing:
                return self._err(
                    409,
                    "IDEMPOTENCY_IN_PROGRESS",
                    "Request with this Idempotency-Key is still being processed; retry shortly",
                    {"Retry-After": "2"},
                )
            if existing["path"] != request.url.path:
                return self._err(422, "IDEMPOTENCY_KEY_REUSED", "Idempotency-Key already used for a different endpoint")
            if existing["body_hash"] != body_hash:
                return self._err(422, "IDEMPOTENCY_MISMATCH", "Idempotency-Key was used with a different request body")
            if existing["state"] == "done":
                if existing.get("secret_redacted"):
                    return self._err(
                        409,
                        "IDEMPOTENT_SECRET_REPLAY",
                        "This response carried a one-time secret and cannot be replayed; issue a new request",
                    )
                return Response(
                    content=existing["body"],
                    status_code=existing["status"],
                    media_type="application/json",
                    headers={"Idempotent-Replayed": "true"},
                )
            upd = existing["updated_at"]
            upd = upd if upd.tzinfo else upd.replace(tzinfo=UTC)
            if now - upd > timedelta(seconds=60):
                r = await db.idempotency_claims.update_one(
                    {"owner": owner, "key": key, "state": "in_progress", "updated_at": existing["updated_at"]},
                    {"$set": {"updated_at": now}},
                )
                if r.modified_count:
                    return None
            if time.time() >= deadline:
                return self._err(
                    409,
                    "IDEMPOTENCY_IN_PROGRESS",
                    "Request with this Idempotency-Key is still being processed; retry shortly",
                    {"Retry-After": "2"},
                )
            await asyncio.sleep(0.25)

    async def _store(self, owner: str, key: str, response, body: bytes) -> None:
        """Persist a replayable copy (gzip-decoded); 5xx or undecodable bodies release the claim instead."""
        stored = body
        if response.headers.get("content-encoding") == "gzip":
            try:
                stored = gzip.decompress(body)
            except (EOFError, OSError):
                stored = None
        if response.status_code < 500 and stored is not None:
            text = stored.decode("utf-8", "replace")
            redacted = response.status_code < 300 and any(f'"{k}"' in text for k in self.SECRET_KEYS)
            await db.idempotency_claims.update_one(
                {"owner": owner, "key": key},
                {
                    "$set": {
                        "state": "done",
                        "status": response.status_code,
                        "body": "" if redacted else text,
                        "secret_redacted": redacted,
                        "updated_at": datetime.now(UTC),
                    }
                },
            )
        else:
            await db.idempotency_claims.delete_one({"owner": owner, "key": key})

    async def dispatch(self, request, call_next):
        key = request.headers.get("idempotency-key")
        path = request.url.path
        if request.method != "POST" or not key or not path.startswith("/api") or path.startswith(OWNER_APP):
            return await call_next(request)  # BKA3a: the owner app's writer lane keeps its own (per link, README §16)
        auth = request.headers.get("authorization", "")
        try:
            sub = (
                jwt.decode(auth[7:], options={"verify_signature": False}).get("sub")
                if auth.lower().startswith("bearer ")
                else None
            )
        except Exception:
            logging.getLogger(__name__).debug("handled error", exc_info=True)
            sub = None
        owner = sub or request.headers.get("x-forwarded-for", request.client.host if request.client else "anon")
        raw = await request.body()
        body_hash = hashlib.sha256(raw).hexdigest()
        now = datetime.now(UTC)
        try:
            await db.idempotency_claims.insert_one(
                {
                    "owner": owner,
                    "key": key,
                    "path": request.url.path,
                    "body_hash": body_hash,
                    "state": "in_progress",
                    "created_at": now,
                    "updated_at": now,
                }
            )
        except Exception:
            logging.getLogger(__name__).debug("handled error", exc_info=True)
            early = await self._resolve_existing(owner, key, request, body_hash, now)
            if early is not None:
                return early
        try:
            response = await call_next(request)
        except Exception:
            await db.idempotency_claims.delete_one({"owner": owner, "key": key, "state": "in_progress"})
            raise
        body = b"".join([chunk async for chunk in response.body_iterator])
        await self._store(owner, key, response, body)
        return Response(
            content=body,
            status_code=response.status_code,
            media_type=response.media_type,
            headers=dict(response.headers),
        )


def metrics_snapshot() -> dict:
    out = {}
    for k, m in METRICS.items():
        out[k] = {
            **m,
            "avg_ms": round(m["total_ms"] / m["count"], 1) if m["count"] else 0,
            "max_ms": round(m["max_ms"], 1),
            "total_ms": round(m["total_ms"], 1),
        }
    return {"uptime_s": round(time.time() - START_TIME), "routes": out}
