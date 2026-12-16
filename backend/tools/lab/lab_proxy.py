"""S9 lab front door: serves the built app (frontend/build) and proxies /api to the lab backend, so throttled phone
browsers open the real app against the lab DB. Usage: python tools/lab/lab_proxy.py <listen_port> <backend_port>"""

import os
import sys

import httpx
import uvicorn
from starlette.applications import Starlette
from starlette.responses import FileResponse, Response
from starlette.routing import Route

BUILD = os.path.join(os.path.dirname(__file__), "..", "..", "..", "frontend", "build")
UP = f"http://127.0.0.1:{sys.argv[2]}"
client = httpx.AsyncClient(base_url=UP, timeout=120)
HOP = {"host", "content-length", "connection", "transfer-encoding", "content-encoding"}


async def proxy(req):  # raw bytes: the browser receives the backend's own gzip, so KB on the wire are real
    rq = client.build_request(req.method, req.url.path + (f"?{req.url.query}" if req.url.query else ""),
                              content=await req.body(), headers={k: v for k, v in req.headers.items() if k not in HOP - {"content-encoding"}})  # fmt: skip
    r = await client.send(rq, stream=True)
    body = b"".join([c async for c in r.aiter_raw()])
    await r.aclose()
    keep = HOP - {"content-encoding"}
    return Response(body, r.status_code, {k: v for k, v in r.headers.items() if k.lower() not in keep})


async def static(req):
    p = os.path.normpath(os.path.join(BUILD, req.path_params.get("p", "")))
    if p.startswith(os.path.normpath(BUILD)) and os.path.isfile(p):
        return FileResponse(p, headers={"cache-control": "public, max-age=31536000"} if "/static/" in p else {})
    return FileResponse(os.path.join(BUILD, "index.html"), headers={"cache-control": "no-cache"})


app = Starlette(routes=[Route("/api/{x:path}", proxy, methods=["GET", "POST", "PUT", "PATCH", "DELETE"]),
                        Route("/{p:path}", static)])  # fmt: skip

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=int(sys.argv[1]), log_level="warning")
