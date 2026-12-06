"""3SB: a local stand-in for Supabase Storage (REST subset + signed upload / view URLs + TUS resumable), so the suite and
QA tools never write to the real project. Objects and bucket settings live on disk under KKT_FAKE_SUPABASE_DIR (/tmp), so a
restart of the fake keeps every stored object. GET /stats → write counters.
`use_fake()` points this process (and the backends it spawns) at it, with the real-storage guard on."""

import base64
import json
import os
import secrets
import shutil
import socket
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse

PORT = int(os.environ.get("KKT_FAKE_SUPABASE_PORT", "8096"))
ROOT = os.environ.get("KKT_FAKE_SUPABASE_DIR", "/tmp/kkt_fake_supabase")
URL = f"http://127.0.0.1:{PORT}"
KEY = "fake-service-role-key"
BUCKETS: dict = {}
UP_TOKENS: dict = {}
VIEW_TOKENS: dict = {}
TUS: dict = {}
STATS = {"writes": 0, "bytes": 0}
FAULT = {"n429": 0, "scope": "", "retry_after": "1", "visible_ms": 0, "up_ttl": 7200, "tus_cut": 0}  # POST /fault?…
VISIBLE_AT: dict = {}  # read-after-write delay: (bucket, path) → epoch when reads may see it
DELAY = {"s": float(os.environ.get("KKT_FAKE_SUPABASE_DELAY_MS") or 0) / 1000}  # POST /delay?ms=250 → cross-region RTT


class _Answered(Exception):
    """A fault answer was already sent."""


def _save_buckets():
    with open(os.path.join(ROOT, "_buckets.json"), "w") as f:
        json.dump(BUCKETS, f)


def _load_buckets():
    f = os.path.join(ROOT, "_buckets.json")
    if os.path.isfile(f):
        BUCKETS.update(json.load(open(f)))


def _file(bucket: str, path: str) -> str:
    return os.path.join(ROOT, bucket, unquote(path).lstrip("/").replace("..", "_"))


class _H(BaseHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except _Answered:
            pass

    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _send(self, code: int, body=b"", ctype="application/json", headers=None):
        if isinstance(body, (dict, list)):
            body = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Expose-Headers", "Location, Upload-Offset, Upload-Length, Tus-Resumable")
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _body(self) -> bytes:
        n = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(n) if n else b""

    def _admin(self) -> bool:
        if self.headers.get("apikey") != KEY:
            self._send(403, {"statusCode": "403", "error": "Unauthorized"})
            return False
        return True

    def _parts(self):
        if DELAY["s"] and self.headers.get("apikey"):  # server ⇄ Supabase only (browser ⇄ Supabase is near)
            time.sleep(DELAY["s"])
        if (
            FAULT["n429"] > 0
            and self.headers.get("apikey")
            and not self.path.startswith(("/delay", "/fault"))
            and FAULT["scope"] in self.path  # every fault is scoped to one test's object: parallel workers never see it
        ):
            FAULT["n429"] -= 1
            self._body()
            self._send(
                429, {"statusCode": "429", "error": "too_many_requests"}, headers={"Retry-After": FAULT["retry_after"]}
            )
            raise _Answered
        u = urlparse(self.path)
        return u.path[len("/storage/v1") :], parse_qs(u.query)

    def _store(self, bucket: str, path: str, data: bytes, ctype: str) -> bool:
        b = BUCKETS.get(bucket)
        if not b:
            self._send(404, {"statusCode": "404", "error": "Bucket not found"})
            return False
        if b.get("file_size_limit") and len(data) > b["file_size_limit"]:
            self._send(
                413,
                {
                    "statusCode": "413",
                    "error": "Payload too large",
                    "message": "The object exceeded the maximum allowed size",
                },
            )
            return False
        mimes = b.get("allowed_mime_types")
        if mimes and ctype.split(";")[0] not in mimes:
            self._send(
                415,
                {"statusCode": "415", "error": "invalid_mime_type", "message": f"mime type {ctype} is not supported"},
            )
            return False
        f = _file(bucket, path)
        os.makedirs(os.path.dirname(f), exist_ok=True)
        with open(f, "wb") as out:
            out.write(data)
        with open(f + ".meta", "w") as m:
            json.dump({"ctype": ctype, "size": len(data)}, m)
        STATS["writes"] += 1
        if FAULT["visible_ms"] and FAULT["scope"] in path:
            VISIBLE_AT[(bucket, path)] = time.time() + FAULT["visible_ms"] / 1000
        STATS["bytes"] += len(data)
        return True

    def _read(self, bucket: str, path: str, head_only=False):
        f = _file(bucket, path)
        if not os.path.isfile(f) or VISIBLE_AT.get((bucket, path), 0) > time.time():
            return self._send(  # as the real project: 400 (a HEAD gets no body), NoSuchKey
                400, {"statusCode": "404", "error": "not_found", "message": "Object not found", "code": "NoSuchKey"}
            )
        meta = json.load(open(f + ".meta"))
        data = open(f, "rb").read()
        rng = self.headers.get("Range")
        if rng and not head_only:
            a, _, z = rng.split("=", 1)[1].partition("-")
            a, z = int(a), min(int(z) if z else len(data) - 1, len(data) - 1)
            return self._send(206, data[a : z + 1], meta["ctype"], {"Content-Range": f"bytes {a}-{z}/{len(data)}"})
        if head_only:
            self.send_response(200)
            self.send_header("Content-Type", meta["ctype"])
            self.send_header("Content-Length", str(meta["size"]))
            self.end_headers()
            return None
        dl = getattr(self, "_dl", None)
        self._dl = None
        return self._send(
            200, data, meta["ctype"], {"Content-Disposition": f'attachment; filename="{dl}"'} if dl else None
        )

    # ---- verbs ----
    def do_OPTIONS(self):
        self._send(
            204,
            b"",
            headers={
                "Access-Control-Allow-Methods": "GET,POST,PUT,PATCH,HEAD,DELETE",
                "Access-Control-Allow-Headers": "*",
            },
        )

    def do_GET(self):
        if self.path.startswith("/stats"):
            return self._send(200, STATS)
        p, q = self._parts()
        if p in ("/bucket", "/bucket/"):
            return self._admin() and self._send(200, list(BUCKETS.values()))
        if p.startswith("/bucket/"):
            if not self._admin():
                return None
            b = BUCKETS.get(p[len("/bucket/") :])
            return self._send(200, b) if b else self._send(404, {"error": "Bucket not found"})
        if p.startswith("/object/sign/"):
            t = VIEW_TOKENS.get((q.get("token") or [""])[0])
            if not t or t[2] < time.time():
                return self._send(400, {"statusCode": "400", "error": "InvalidJWT", "message": "jwt expired"})
            self._dl = (q.get("download") or [None])[0]
            return self._read(t[0], t[1])
        if p.startswith("/object/public/"):
            b, _, path = p[len("/object/public/") :].partition("/")
            if not (BUCKETS.get(b) or {}).get("public"):
                return self._send(400, {"error": "not_found", "message": "Object not found"})
            return self._read(b, path)
        if p.startswith("/object/authenticated/") or p.startswith("/object/"):
            if not self._admin():
                return None
            rest = (
                p[len("/object/authenticated/") :] if p.startswith("/object/authenticated/") else p[len("/object/") :]
            )
            b, _, path = rest.partition("/")
            return self._read(b, path)
        return self._send(404, {"error": "no route"})

    def do_HEAD(self):
        p, _ = self._parts()
        if p.startswith("/upload/resumable/"):
            u = TUS.get(p.rsplit("/", 1)[1])
            if not u:
                return self._send(404)
            self.send_response(200)
            self.send_header("Upload-Offset", str(len(u["data"])))
            self.send_header("Upload-Length", str(u["length"]))
            self.send_header("Tus-Resumable", "1.0.0")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            return None
        if self.headers.get("apikey") != KEY:
            return self._send(403)
        rest = p[len("/object/authenticated/") :] if p.startswith("/object/authenticated/") else p[len("/object/") :]
        b, _, path = rest.partition("/")
        return self._read(b, path, head_only=True)

    def do_POST(self):
        if self.path.startswith("/fault"):
            q = parse_qs(urlparse(self.path).query)
            for k in FAULT:
                if k in q:
                    FAULT[k] = q[k][0] if k in ("retry_after", "scope") else int(q[k][0])
            return self._send(200, dict(FAULT))
        if self.path.startswith("/delay"):
            DELAY["s"] = float(parse_qs(urlparse(self.path).query).get("ms", ["0"])[0]) / 1000
            self._body()
            return self._send(200, {"delay_ms": DELAY["s"] * 1000})
        p, q = self._parts()
        if p in ("/bucket", "/bucket/"):
            if not self._admin():
                return None
            d = json.loads(self._body() or b"{}")
            if d["id"] in BUCKETS:
                return self._send(
                    409, {"statusCode": "409", "error": "Duplicate", "message": "The resource already exists"}
                )
            BUCKETS[d["id"]] = {
                "id": d["id"],
                "name": d.get("name", d["id"]),
                "public": bool(d.get("public")),
                "file_size_limit": d.get("file_size_limit"),
                "allowed_mime_types": d.get("allowed_mime_types"),
            }
            _save_buckets()
            return self._send(200, {"name": d["id"]})
        if p.startswith("/object/upload/sign/"):
            if not self._admin():
                return None
            self._body()
            b, _, path = p[len("/object/upload/sign/") :].partition("/")
            tok = secrets.token_urlsafe(24)
            ttl = FAULT["up_ttl"] if FAULT["scope"] in path else 7200
            UP_TOKENS[tok] = (b, unquote(path), time.time() + ttl)
            return self._send(200, {"url": f"/object/upload/sign/{b}/{path}?token={tok}", "token": tok})
        if p.startswith("/object/sign/") and "/" not in p[len("/object/sign/") :]:  # batch: {expiresIn, paths}
            if not self._admin():
                return None
            d = json.loads(self._body() or b"{}")
            b, out = p[len("/object/sign/") :], []
            for path in d.get("paths", []):
                tok = secrets.token_urlsafe(24)
                VIEW_TOKENS[tok] = (b, path, time.time() + int(d.get("expiresIn") or 60))
                ok = os.path.isfile(_file(b, path))
                out.append(
                    {
                        "path": path,
                        "signedURL": f"/object/sign/{b}/{path}?token={tok}" if ok else None,
                        "error": None if ok else "Either the object does not exist or you do not have access to it",
                    }
                )
            return self._send(200, out)
        if p.startswith("/object/sign/"):
            if not self._admin():
                return None
            d = json.loads(self._body() or b"{}")
            b, _, path = p[len("/object/sign/") :].partition("/")
            if not os.path.isfile(_file(b, unquote(path))):  # as the real project: no link for a missing object
                return self._send(
                    400, {"statusCode": "404", "error": "not_found", "message": "Object not found", "code": "NoSuchKey"}
                )
            tok = secrets.token_urlsafe(24)
            VIEW_TOKENS[tok] = (b, unquote(path), time.time() + int(d.get("expiresIn") or 60))
            return self._send(200, {"signedURL": f"/object/sign/{b}/{path}?token={tok}"})
        if p.startswith("/object/list/"):
            if not self._admin():
                return None
            d = json.loads(self._body() or b"{}")
            b = p[len("/object/list/") :]
            base = _file(b, d.get("prefix", ""))
            out = []
            if os.path.isdir(base):
                for n in sorted(os.listdir(base)):
                    if n.endswith(".meta"):
                        continue
                    full = os.path.join(base, n)
                    out.append(
                        {"name": n, "metadata": json.load(open(full + ".meta")) if os.path.isfile(full) else None}
                    )
            return self._send(200, out)
        if p in ("/upload/resumable", "/upload/resumable/"):  # as the real project: a signature is not a JWT here
            return self._send(400, {"statusCode": "403", "code": "AccessDenied", "message": "Invalid Compact JWS"})
        if p in ("/upload/resumable/sign", "/upload/resumable/sign/"):
            tok = self.headers.get("x-signature") or ""
            t = UP_TOKENS.get(tok)
            meta = {}
            for kv in (self.headers.get("Upload-Metadata") or "").split(","):
                if " " in kv.strip():
                    k, v = kv.strip().split(" ", 1)
                    meta[k] = base64.b64decode(v).decode()
            if not t or t[2] < time.time() or (t[0], t[1]) != (meta.get("bucketName"), meta.get("objectName")):
                return self._send(403, {"error": "invalid signature"})
            uid = secrets.token_hex(8)
            TUS[uid] = {
                "bucket": t[0],
                "path": t[1],
                "ctype": meta.get("contentType", "application/octet-stream"),
                "length": int(self.headers.get("Upload-Length") or 0),
                "data": bytearray(),
            }
            first = self._body()
            TUS[uid]["data"] += first
            loc = f"{URL}/storage/v1/upload/resumable/sign/{uid}"
            return self._finish_tus(uid, 201, {"Location": loc})
        if p.startswith("/object/"):
            return self._put_admin(p)
        return self._send(404, {"error": "no route"})

    def _finish_tus(self, uid, code, headers):
        u = TUS[uid]
        if len(u["data"]) >= u["length"]:
            if not self._store(u["bucket"], u["path"], bytes(u["data"]), u["ctype"]):
                return None
        return self._send(
            code, b"", headers={**headers, "Upload-Offset": str(len(u["data"])), "Tus-Resumable": "1.0.0"}
        )

    def do_PATCH(self):
        p, _ = self._parts()
        uid = p.rsplit("/", 1)[1]
        u = TUS.get(uid)
        if not u:
            return self._send(404)
        if int(self.headers.get("Upload-Offset") or 0) != len(u["data"]):
            return self._send(409, {"error": "offset mismatch"})
        body = self._body()
        if FAULT["tus_cut"] and FAULT["scope"] in u["path"]:
            body, FAULT["tus_cut"] = body[: FAULT["tus_cut"]], 0
        u["data"] += body
        return self._finish_tus(uid, 204, {})

    def _put_admin(self, p):
        if not self._admin():
            return None
        b, _, path = p[len("/object/") :].partition("/")
        if os.path.exists(_file(b, path)) and self.headers.get("x-upsert") != "true":
            self._body()
            return self._send(
                400, {"statusCode": "409", "error": "Duplicate", "message": "The resource already exists"}
            )
        if self._store(b, path, self._body(), self.headers.get("Content-Type") or "application/octet-stream"):
            return self._send(200, {"Key": f"{b}/{path}"})
        return None

    def do_PUT(self):
        p, q = self._parts()
        if p.startswith("/bucket/"):
            if not self._admin():
                return None
            d = json.loads(self._body() or b"{}")
            b = BUCKETS.get(p[len("/bucket/") :])
            if not b:
                return self._send(404, {"error": "Bucket not found"})
            b.update({k: d[k] for k in ("public", "file_size_limit", "allowed_mime_types") if k in d})
            _save_buckets()
            return self._send(200, {"message": "Successfully updated"})
        if p.startswith("/object/upload/sign/"):
            t = UP_TOKENS.get((q.get("token") or [""])[0])
            b, _, path = p[len("/object/upload/sign/") :].partition("/")
            if not t or t[2] < time.time() or (t[0], t[1]) != (b, unquote(path)):
                self._body()
                return self._send(400, {"statusCode": "403", "error": "InvalidJWT"})
            if self._store(
                b, unquote(path), self._body(), self.headers.get("Content-Type") or "application/octet-stream"
            ):
                return self._send(200, {"Key": f"{b}/{path}"})
            return None
        return self._put_admin(p)

    def do_DELETE(self):
        if not self._admin():
            return None
        p, _ = self._parts()
        b = p[len("/object/") :].strip("/")
        d = json.loads(self._body() or b"{}")
        out = []
        for path in d.get("prefixes", []):
            f = _file(b, path)
            for x in (f, f + ".meta"):
                if os.path.exists(x):
                    os.remove(x)
            out.append({"name": path})
        return self._send(200, out)


def _up() -> bool:
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", PORT)) == 0


def ensure() -> str:
    """Start the fake (a detached process, so it outlives any one pytest worker) unless one already listens."""
    import subprocess
    import sys

    if not _up():
        subprocess.Popen(
            [sys.executable, os.path.abspath(__file__)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        for _ in range(50):
            if _up():
                break
            time.sleep(0.1)
    return URL


def use_fake() -> str:
    os.environ["KKT_SUPABASE_URL"] = ensure()
    os.environ["KKT_SUPABASE_KEY"] = KEY
    os.environ["KKT_STORAGE_GUARD"] = "1"
    return URL


def serve():
    if os.environ.get("KKT_FAKE_SUPABASE_FRESH") == "1":
        shutil.rmtree(ROOT, ignore_errors=True)
    os.makedirs(ROOT, exist_ok=True)
    _load_buckets()
    try:
        ThreadingHTTPServer(("127.0.0.1", PORT), _H).serve_forever()
    except OSError:
        pass


if __name__ == "__main__":
    serve()
