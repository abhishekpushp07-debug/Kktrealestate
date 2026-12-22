"""BKA3a (BKA D3): the owner app's writer lane, generic (BKA3a/3b/3c/5a/life reuse it unchanged).
writer = device + fresh rights on every call (no auth cache) + the company scope + 30 writes/min per link; run() adds the
required Idempotency-Key, the Emergency Lock check right before the write, a per-process write gate and the audit tag.
(company, link, key) → the stored final answer for 24 h; what is stored is the STORE table (docs/owner-app/README)."""

import asyncio
import hashlib
import os
import re
import time
from datetime import UTC, datetime

import orjson
from fastapi import Depends, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import Response
from pydantic import ValidationError
from pymongo.errors import DuplicateKeyError
from starlette.exceptions import HTTPException

from core import company_scope as cs
from core.errors import ApiError
from db import db
from deps import enforce_rate_limit
from routers import owner_app as OA
from services import emergency_lock as EL
from services.p5_label import P5JSONResponse
from utils import VIA

PER_MIN = 30  # REQ-1498
GATE = {"max": int(os.environ.get("OWNER_APP_MAX_WRITES") or 2), "line": 20, "wait_s": 5.0, "retry_s": 5}
GATES = {"slow_down": 0, "running": 0, "waiting": 0, "peak": 0}
TTL_S, WAIT_S = 24 * 3600, 5.0
KEY = re.compile(r"^[A-Za-z0-9_-]{8,128}$")
STORED_409 = {"DUPLICATE_PHONE", "DUPLICATE_PAN", "VERSION_CONFLICT"}  # business 409s; any other 409 is transient
STORED = {400, 409, 410, 413, 415, 422}  # + every 2xx; never 401/403/404/423/429/5xx (the same key retries)


class Unstored(Exception):  # noqa: N818
    """A 200 the key must not keep (BKA3b: "already yours" — a lost-response retry looks like success, a later one is real)."""

    def __init__(self, content):
        self.content = content


async def writer(request: Request, d=Depends(OA.device)) -> tuple[dict, dict]:
    """REQ-1496/1498: the person's rights read fresh (device may reuse a checked key for reads; a write never does)."""
    link, user, co, eff = await OA._check(request, d[0]["company_id"], OA._bearer(request))
    try:
        await enforce_rate_limit(f"ownerapp-writes:{link['id']}", PER_MIN, 60)
    except ApiError as e:
        raise ApiError(429, "Too many app changes — wait a moment", "SLOW_DOWN", e.extra) from None
    return link, user | {"company": co or {}, "role_label": OA.role_of(user, eff)}


def stored(status: int, code: str | None) -> bool:
    if 200 <= status < 300:
        return True
    return status in STORED and (status != 409 or code in STORED_409)


async def _fingerprint(request: Request) -> str:
    raw = await request.body()
    if raw and "json" in (request.headers.get("content-type") or ""):
        try:
            raw = orjson.dumps(orjson.loads(raw), option=orjson.OPT_SORT_KEYS)
        except orjson.JSONDecodeError:
            pass
    return hashlib.sha256(f"{request.method} {request.url.path}\n".encode() + raw).hexdigest()


def _render(request: Request, e: Exception):
    for k in type(e).__mro__:
        if h := request.app.exception_handlers.get(k):
            return h(request, e)
    raise e


def model(cls, body: dict):
    """The website's body model, checked here so a 422 is an answer the key keeps (FastAPI's own 422 would not be)."""
    try:
        return cls.model_validate(body)
    except ValidationError as e:
        raise RequestValidationError([{**x, "loc": ("body", *x["loc"])} for x in e.errors(include_url=False)]) from None


async def run(request: Request, d: tuple, call, status: int = 200) -> Response:
    """REQ-1493…1497: one write under the Idempotency-Key. `call` runs the website handler in-process."""
    key = request.headers.get("idempotency-key") or ""
    if not KEY.match(key):
        raise ApiError(428, "Idempotency-Key header required (one id per user action)", "IDEMPOTENCY_KEY_REQUIRED")
    link, sha = d[0], await _fingerprint(request)
    q = {"company_id": link["company_id"], "link_id": link["id"], "key": key}
    try:
        await db.owner_app_idempotency.insert_one({**q, "sha": sha, "state": "pending", "path": request.url.path,
                               "created_at": datetime.now(UTC)})  # fmt: skip
    except DuplicateKeyError:
        return await _replay(q, sha)
    try:
        if link["company_id"] in cs.RESETTING:
            raise ApiError(409, "Launch reset in progress — back in a few minutes", "LAUNCH_RESET")  # LR1
        if link["company_id"] in cs.LOCKED:
            raise ApiError(*EL.LOCKED)  # REQ-1497: checked again right before the write
        async with OA._gate(GATE, GATES):
            via = VIA.set("owner_app")
            try:
                res = await call()
            finally:
                VIA.reset(via)
        resp, keep = P5JSONResponse(jsonable_encoder(res), status_code=status), True
    except Unstored as u:
        resp, keep = P5JSONResponse(jsonable_encoder(u.content)), False
    except (HTTPException, RequestValidationError) as e:
        resp = await _render(request, e)
        code = getattr(e, "code", None) or ("VALIDATION_ERROR" if isinstance(e, RequestValidationError) else None)
        keep = stored(resp.status_code, code)
    except BaseException:
        await db.owner_app_idempotency.delete_one({**q, "state": "pending"})
        raise
    if keep:
        await db.owner_app_idempotency.update_one(
            q, {"$set": {"state": "done", "status": resp.status_code, "body": resp.body}}
        )
    else:
        await db.owner_app_idempotency.delete_one({**q, "state": "pending"})
    return resp


async def _replay(q: dict, sha: str) -> Response:
    end = time.monotonic() + WAIT_S
    while True:
        row = await db.owner_app_idempotency.find_one(q, {"_id": 0})
        if row and row["sha"] != sha:
            raise ApiError(422, "This Idempotency-Key was used for a different change", "IDEMPOTENCY_MISMATCH")
        if row and row["state"] == "done":
            return Response(row["body"], row["status"], media_type="application/json",
                            headers={"Idempotent-Replay": "true"})  # fmt: skip
        if not row or time.monotonic() > end:  # gone: the first answer was transient; the app sends it again
            raise ApiError(409, "This change is still being made — try again in a moment", "IDEMPOTENCY_IN_PROGRESS",
                           {"retry_after": 2})  # fmt: skip
        await asyncio.sleep(0.1)
