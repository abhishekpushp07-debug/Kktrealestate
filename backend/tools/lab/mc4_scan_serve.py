"""Lab only: serve a frontend build and pass /api to a scratch backend on one origin (the MC4 screen wording scan).
python tools/lab/mc4_scan_serve.py --build /tmp/wt_scan_build --api http://127.0.0.1:8031 --port 8098"""

import argparse
from pathlib import Path

import httpx
import uvicorn
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import FileResponse, Response
from starlette.routing import Route

HOP = {"content-encoding", "transfer-encoding", "connection", "content-length"}


def app_for(build: Path, api: str) -> Starlette:
    client = httpx.AsyncClient(base_url=api, timeout=120)

    async def proxy(request: Request):
        r = await client.request(request.method, request.url.path, params=request.query_params,
                                 headers={k: v for k, v in request.headers.items() if k.lower() != "host"},
                                 content=await request.body())  # fmt: skip
        resp = Response(r.content, r.status_code, {k: v for k, v in r.headers.items() if k.lower() not in HOP})
        for c in r.headers.get_list("set-cookie"):
            resp.headers.append("set-cookie", c.replace("; Secure", ""))
        return resp

    async def static(request: Request):
        f = (build / request.url.path.lstrip("/")).resolve()
        return FileResponse(f if f.is_file() and build in f.parents else build / "index.html")

    return Starlette(routes=[Route("/api/{p:path}", proxy, methods=["GET", "POST", "PUT", "PATCH", "DELETE"]),
                             Route("/{p:path}", static)])  # fmt: skip


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", required=True)
    ap.add_argument("--api", required=True)
    ap.add_argument("--port", type=int, default=8098)
    x = ap.parse_args()
    uvicorn.run(app_for(Path(x.build).resolve(), x.api), host="127.0.0.1", port=x.port, log_level="warning")
