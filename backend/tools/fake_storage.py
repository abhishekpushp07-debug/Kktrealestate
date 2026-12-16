"""3S REQ-467: a local stand-in for Emergent File & media storage (same HTTP shape as /objstore/api/v1/storage), so the
test suite and QA tools never write to the real, un-deletable 5 GB. Objects live under KKT_FAKE_STORAGE_DIR (/tmp).
Counters (bytes / objects written) are readable at GET /stats.  `ensure()` starts it once per machine (port 8095)."""

import io
import json
import os
import re
import shutil
import socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote

PORT = int(os.environ.get("KKT_FAKE_STORAGE_PORT", "8095"))
ROOT = os.environ.get("KKT_FAKE_STORAGE_DIR", "/tmp/kkt_fake_storage")
URL = f"http://127.0.0.1:{PORT}/objstore/api/v1/storage"
PREFIX = "/objstore/api/v1/storage"
STATS = {"puts": 0, "bytes": 0}


def _file(path: str) -> str:
    return os.path.join(ROOT, unquote(path).lstrip("/").replace("..", "_"))


class _H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _send(self, code: int, body: bytes = b"", ctype: str = "application/json"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _obj(self):
        return self.path.split("?")[0][len(PREFIX + "/objects/") :]

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        self.rfile.read(n)
        self._send(200, json.dumps({"storage_key": "fake-key"}).encode())

    def do_PUT(self):
        f = _file(self._obj())
        os.makedirs(os.path.dirname(f), exist_ok=True)
        size = 0
        with open(f, "wb") as out:
            if self.headers.get("Transfer-Encoding", "").lower() == "chunked":
                while True:
                    ln = int(self.rfile.readline().strip() or b"0", 16)
                    if not ln:
                        self.rfile.readline()
                        break
                    out.write(self.rfile.read(ln))
                    self.rfile.readline()
                    size += ln
            else:
                left = int(self.headers.get("Content-Length") or 0)
                while left:
                    b = self.rfile.read(min(left, 1 << 20))
                    if not b:
                        break
                    out.write(b)
                    left -= len(b)
                    size += len(b)
        with open(f + ".ctype", "w") as c:
            c.write(self.headers.get("Content-Type") or "application/octet-stream")
        STATS["puts"] += 1
        STATS["bytes"] += size
        self._send(200, json.dumps({"path": self._obj(), "size": size}).encode())

    def do_GET(self):
        if self.path.startswith(PREFIX + "/stats"):
            return self._send(200, json.dumps(STATS).encode())
        f = _file(self._obj())
        if not os.path.isfile(f):
            if re.search(
                r"/seed-[^/]*\.(jpe?g|png|webp)$", self._obj()
            ):  # preview-snapshot seed photos live only in real storage
                return self._send(200, _placeholder(), "image/jpeg")
            return self._send(404, b'{"detail":"not found"}')
        ctype = open(f + ".ctype").read() if os.path.exists(f + ".ctype") else "application/octet-stream"
        with open(f, "rb") as src:
            self._send(200, src.read(), ctype)

    def do_DELETE(self):
        f = _file(self._obj())
        for x in (f, f + ".ctype"):
            if os.path.exists(x):
                os.remove(x)
        self._send(204)


def _placeholder() -> bytes:
    from PIL import Image

    buf = io.BytesIO()
    Image.new("RGB", (64, 48), (180, 160, 120)).save(buf, "JPEG")
    return buf.getvalue()


def ensure() -> str:
    """Start the fake server (a detached process, so it outlives any one pytest worker) unless one already listens."""
    import subprocess
    import sys
    import time

    def up():
        with socket.socket() as s:
            return s.connect_ex(("127.0.0.1", PORT)) == 0

    if not up():
        subprocess.Popen(
            [sys.executable, os.path.abspath(__file__)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        for _ in range(50):
            if up():
                break
            time.sleep(0.1)
    return URL


def serve():
    shutil.rmtree(ROOT, ignore_errors=True)
    os.makedirs(ROOT, exist_ok=True)
    try:
        ThreadingHTTPServer(("127.0.0.1", PORT), _H).serve_forever()
    except OSError:  # another process won the race
        pass


def use_fake() -> str:
    """For QA tools: point this process (and the backends it spawns) at the fake, with the real-storage guard on."""
    os.environ["KKT_STORAGE_URL"] = ensure()
    os.environ["KKT_STORAGE_GUARD"] = "1"
    return os.environ["KKT_STORAGE_URL"]


if __name__ == "__main__":
    serve()
