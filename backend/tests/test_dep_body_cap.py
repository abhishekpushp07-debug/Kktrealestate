"""DEP B3: the streamed body cap (chunked bodies with no Content-Length) and explicit form limits (GHSA-82w8)."""

import json
import os
import select
import socket
import time
from urllib.parse import urlparse

import psutil
import requests

from tests.test_a3_status import API

U = urlparse(API)
CHUNK = b"x" * 65536


def _server_rss() -> int:
    for c in psutil.net_connections(kind="tcp"):
        if c.status == psutil.CONN_LISTEN and c.laddr.port == U.port and c.pid:
            return psutil.Process(c.pid).memory_info().rss
    return 0


def _chunked(path: str, token: str, total: int, ctype: str = "application/json", method: str = "POST", extra: str = ""):
    """Send `total` bytes chunked (no Content-Length) and stop as soon as the server answers: (status, body, sent)."""
    s = socket.create_connection((U.hostname, U.port), timeout=30)
    s.sendall(
        f"{method} {path} HTTP/1.1\r\nHost: {U.hostname}\r\nAuthorization: Bearer {token}\r\nContent-Type: {ctype}\r\n"
        f"{extra}Transfer-Encoding: chunked\r\nConnection: close\r\n\r\n".encode()
    )
    sent = 0
    try:
        while sent < total:
            if select.select([s], [], [], 0)[0]:
                break  # the server already answered
            s.sendall(b"%x\r\n" % len(CHUNK) + CHUNK + b"\r\n")
            sent += len(CHUNK)
        else:
            s.sendall(b"0\r\n\r\n")
    except (BrokenPipeError, ConnectionResetError):
        pass
    data, t = b"", time.time()
    while time.time() - t < 30:
        r = select.select([s], [], [], 1)[0]
        if not r:
            continue
        b = s.recv(65536)
        if not b:
            break
        data += b
        if b"\r\n\r\n" in data and data.split(b"\r\n\r\n", 1)[1].rstrip().endswith(b"}"):
            break
    s.close()
    head, _, body = data.partition(b"\r\n\r\n")
    status = int(head.split(b" ")[1])
    if b"chunked" in head.lower():
        body = b"".join(body.split(b"\r\n")[1::2])
    return status, json.loads(body), sent


def test_chunked_oversize_json_is_refused_early_with_flat_memory(admin_headers):
    tok = admin_headers["Authorization"].split()[1]
    rss0 = _server_rss()
    st, js, sent = _chunked("/api/customers", tok, 40 * 1024 * 1024)
    rss1 = _server_rss()
    assert st == 413 and js["code"] == "PAYLOAD_TOO_LARGE" and js["error"]["code"] == "PAYLOAD_TOO_LARGE", (st, js)
    assert js["request_id"] and js["error"]["message"] == "Request body too large (max 2 MB)"
    assert sent < 12 * 1024 * 1024, sent  # answered long before the 40 MB were sent
    assert rss1 - rss0 < 24 * 1024 * 1024, (rss0, rss1)  # never buffered the body


def test_chunked_oversize_upload_part_is_refused_at_its_own_cap(admin_headers):
    from pymongo import MongoClient

    db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    blk = db.blocks.find_one({"milestones.0": {"$exists": True}}, {"_id": 0})
    meta = {"filename": "stage.jpg", "size": 9_000_000, "entity_type": "milestone", "entity_id": f"{blk['id']}:1",
            "kind": "construction_photo", "project_id": blk["project_id"]}  # fmt: skip
    u = requests.post(f"{API}/uploads/init", json=meta, headers=admin_headers, timeout=30)
    assert u.status_code in (200, 201), u.text
    tok = admin_headers["Authorization"].split()[1]
    sha = f"X-Part-Sha256: {'0' * 64}\r\n"
    st, js, sent = _chunked(
        f"/api/uploads/{u.json()['id']}/parts/1", tok, 30 * 1024 * 1024, "application/octet-stream", "PUT", sha
    )
    assert st == 413 and js["code"] == "PAYLOAD_TOO_LARGE", (st, js)
    assert sent < 16 * 1024 * 1024, sent  # the 5 MB part cap, not the 30 MB sent


def test_chunked_within_the_cap_still_works(admin_headers):
    tok = admin_headers["Authorization"].split()[1]
    s = socket.create_connection((U.hostname, U.port), timeout=30)
    body = json.dumps({"name": ""}).encode()
    s.sendall(
        f"POST /api/customers HTTP/1.1\r\nHost: {U.hostname}\r\nAuthorization: Bearer {tok}\r\n"
        "Content-Type: application/json\r\nTransfer-Encoding: chunked\r\nConnection: close\r\n\r\n".encode()
        + b"%x\r\n" % len(body)
        + body
        + b"\r\n0\r\n\r\n"
    )
    data = b""
    while chunk := s.recv(65536):
        data += chunk
    s.close()
    assert int(data.split(b" ")[1]) == 422  # parsed and validated as usual (not a body-size refusal)


def _doc_form(n_fields=0, n_files=1):
    data = {"entity_type": "project", "entity_id": "dep-b3-none"} | {f"f{i}": "x" for i in range(n_fields)}
    files = [("file", (f"a{i}.pdf", b"%PDF-1.4\n%%EOF\n", "application/pdf")) for i in range(n_files)]
    return data, files


def test_too_many_form_fields_or_files_is_400(admin_headers):
    for kw in ({"n_fields": 150}, {"n_files": 25}):
        data, files = _doc_form(**kw)
        r = requests.post(f"{API}/documents", headers=admin_headers, data=data, files=files, timeout=60)
        assert r.status_code == 400, (kw, r.status_code, r.text[:200])
        assert r.json()["error"]["code"] and r.json()["request_id"]


def test_a_normal_form_is_parsed_as_before(admin_headers):
    data, files = _doc_form(n_fields=5)
    r = requests.post(f"{API}/documents", headers=admin_headers, data=data, files=files, timeout=60)
    assert r.status_code == 404 and r.json()["code"] == "NOT_FOUND"  # reached the handler: the project is unknown
    assert os.environ.get("FORM_MAX_FIELDS") in (None, "")  # the documented default (100) is what ran
