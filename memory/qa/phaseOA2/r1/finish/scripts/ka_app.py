"""oa2r1f: toy app for ka_repro.py: one BaseHTTPMiddleware (like the ERP's) + a fast and a slow route."""

import asyncio

from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from starlette.routing import Route


class Pass(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        return await call_next(request)


async def fast(request):
    return JSONResponse({"ok": True})


async def slow(request):
    await asyncio.sleep(float(request.query_params.get("s", "6")))
    return JSONResponse({"ok": True})


app = Starlette(routes=[Route("/fast", fast), Route("/slow", slow)], middleware=[Middleware(Pass)])


async def _gap_body():  # the body, then a short busy-loop gap before the final empty message (what a loaded server does)
    yield b'{"ok":true}'
    await asyncio.sleep(0.05)


async def gap(request):
    from starlette.responses import StreamingResponse

    return StreamingResponse(_gap_body(), headers={"content-length": "11"}, media_type="application/json")


app.router.routes.append(Route("/fast_gap", gap))
