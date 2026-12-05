"""Publish hold: on the preview host a `publish_hold` document pauses the backend (startup writes nothing, every API
call except health is refused) so the first-publish copy stays empty. Any other host drops the hold and starts normally."""

from starlette.responses import JSONResponse

import supa
from db import db

HOLD_COLLECTIONS = ("publish_hold", "publish_note")
MSG = "Publishing in progress — the preview is paused"
OPEN_PATHS = {"/api/health", "/health", "/api/ready"}
ACTIVE = [False]


async def check() -> bool:
    present = [c for c in HOLD_COLLECTIONS if await db[c].find_one({}, {"_id": 1})]
    if not present:
        return False
    if supa.env_name() == "preview":
        ACTIVE[0] = True
        return True
    for c in present:
        await db[c].drop()
    return False


class PublishHoldMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if ACTIVE[0] and scope["type"] == "http" and scope["path"] not in OPEN_PATHS:
            resp = JSONResponse({"detail": MSG, "code": "PUBLISH_HOLD"}, status_code=503)
            return await resp(scope, receive, send)
        await self.app(scope, receive, send)
