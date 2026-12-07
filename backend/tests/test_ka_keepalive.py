"""KA (REQ-1214, REQ-1216): a pipelined keep-alive request that lasts longer than the 5 s keep-alive still gets its response.

uvicorn 0.25.0 arms the keep-alive timer when a response completes while the client's next request is already queued, and never
disarms it, so that next request is cut off at 5 s (encode/uvicorn#2243, fixed in 0.27.1). The test runs whatever uvicorn is
installed, as a real subprocess on a free lab port, with the default HTTP implementation ("auto" = httptools when installed) and
the default keep-alive.
"""

import importlib.util
import socket
import subprocess
import sys
import textwrap
import time

import pytest

APP = textwrap.dedent(
    """
    import asyncio

    from starlette.applications import Starlette
    from starlette.middleware import Middleware
    from starlette.middleware.base import BaseHTTPMiddleware
    from starlette.responses import JSONResponse, StreamingResponse
    from starlette.routing import Route


    class Pass(BaseHTTPMiddleware):  # the ERP's middleware kind
        async def dispatch(self, request, call_next):
            return await call_next(request)


    async def _body():  # full body first, then a short gap before the response ends (a busy server)
        yield b'{"ok":true}'
        await asyncio.sleep(0.05)


    async def quick(request):
        return StreamingResponse(_body(), headers={"content-length": "11"}, media_type="application/json")


    async def slow(request):
        await asyncio.sleep(float(request.query_params["s"]))
        return JSONResponse({"ok": True})


    app = Starlette(routes=[Route("/quick", quick), Route("/slow", slow)], middleware=[Middleware(Pass)])
    """
)


def _free_port():
    while True:
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        if port not in (8001, 8095):
            return port


def _read_response(sock):
    buf = b""
    while b"\r\n\r\n" not in buf:
        chunk = sock.recv(65536)
        if not chunk:
            return None
        buf += chunk
    head, body = buf.split(b"\r\n\r\n", 1)
    length = next(int(h.split(b":")[1]) for h in head.split(b"\r\n") if h.lower().startswith(b"content-length"))
    while len(body) < length:
        chunk = sock.recv(65536)
        if not chunk:
            return None
        body += chunk
    return head.split(b"\r\n")[0].decode()


@pytest.fixture
def server(tmp_path):
    (tmp_path / "ka_app.py").write_text(APP)
    port = _free_port()
    cmd = [
        sys.executable,
        "-m",
        "uvicorn",
        "ka_app:app",
        "--app-dir",
        str(tmp_path),
        "--host",
        "127.0.0.1",
        "--port",
        str(port),
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        for _ in range(100):
            try:
                socket.create_connection(("127.0.0.1", port), timeout=0.2).close()
                break
            except OSError:
                time.sleep(0.1)
        else:
            pytest.fail("uvicorn did not start")
        yield port
    finally:
        proc.terminate()
        proc.wait(timeout=10)


def test_pipelined_keepalive_request_over_5s_gets_its_response(server):
    import uvicorn

    assert importlib.util.find_spec("httptools"), "auto must resolve to httptools, as on the preview and live"
    with socket.create_connection(("127.0.0.1", server), timeout=15) as s:
        s.sendall(b"GET /quick HTTP/1.1\r\nHost: lab\r\n\r\n")
        assert _read_response(s) == "HTTP/1.1 200 OK"
        s.sendall(b"GET /slow?s=6 HTTP/1.1\r\nHost: lab\r\n\r\n")  # at once, on the same kept-alive connection
        t0 = time.perf_counter()
        status = _read_response(s)
        ms = round((time.perf_counter() - t0) * 1000)
    assert status == "HTTP/1.1 200 OK", (
        f"uvicorn {uvicorn.__version__}: the 6 s call got no response (closed after {ms} ms)"
    )
