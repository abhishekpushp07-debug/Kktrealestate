"""3I: unreachable object storage during a resumable upload → 502 STORAGE_ERROR, the same envelope as document uploads."""

import hashlib
import time
import uuid
from types import SimpleNamespace

import pytest
from fastapi import FastAPI, HTTPException
from starlette.testclient import TestClient

import storage
from deps import get_current_user
from routers import files

BODY = (
    b"%PDF-1.4\n%" + uuid.uuid4().hex.encode() + b"\n%EOF"
)  # unique: identical bytes would dedupe to an existing object
UP = {"id": "u1", "user_id": "me", "state": "uploading", "parts": 1, "received": {}, "filename": "a.pdf", "size": len(BODY),
      "company_id": "c1", "entity_type": "booking", "entity_id": "b1", "kind": "other", "project_id": None}  # fmt: skip


class _Col:
    def __init__(self, doc):
        self.doc = doc

    async def find_one(self, *a, **k):
        return dict(self.doc)

    async def update_one(self, *a, **k):
        return None


class _Parts:
    async def find_one(self, *a, **k):
        return {"data": BODY}

    async def create_index(self, *a, **k):
        return None

    async def replace_one(self, *a, **k):
        return None


class _Ledger:
    async def find_one(self, *a, **k):
        return None


class _Db:
    def __init__(self, up):
        self.uploads = _Col(up)
        self.upload_parts = _Parts()
        self.storage_ledger = _Ledger()


@pytest.fixture
def client(monkeypatch):
    import server

    monkeypatch.delenv("KKT_SUPABASE_URL", raising=False)  # this file: the Emergent path (Supabase keys not set)
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.setattr(storage, "STORAGE_URL", "http://127.0.0.1:9")  # refused: storage unreachable
    monkeypatch.setitem(storage._state, "key", "k")
    monkeypatch.setattr(
        storage, "time", SimpleNamespace(sleep=lambda s: None, monotonic=time.monotonic)
    )  # storage backoff only
    app = FastAPI()
    app.include_router(files.router, prefix="/api")
    app.add_exception_handler(HTTPException, server.http_exc_handler)
    app.add_exception_handler(Exception, server.unhandled_exc_handler)
    app.dependency_overrides[get_current_user] = lambda: {"id": "me", "company_id": "c"}
    return lambda up: (monkeypatch.setattr(files, "db", _Db(up)), TestClient(app, raise_server_exceptions=False))[1]


def _is_storage_error(r, what):
    assert r.status_code == 502, r.text
    j = r.json()
    assert j["code"] == "STORAGE_ERROR" and j["error"]["code"] == "STORAGE_ERROR", j
    assert j["detail"].startswith(f"Object storage {what} failed") and j["error"]["message"] == j["detail"], j


def test_part_upload_needs_no_object_storage(client):
    """R0: parts go to the temp part store, so a storage outage doesn't stop the upload until the final object."""
    r = client(UP).put(
        "/api/uploads/u1/parts/1", content=BODY, headers={"X-Part-Sha256": hashlib.sha256(BODY).hexdigest()}
    )
    assert r.status_code == 200, r.text


def test_complete_with_storage_unreachable_is_502_storage_error(client):
    r = client({**UP, "received": {"1": {"size": len(BODY)}}}).post("/api/uploads/u1/complete")
    _is_storage_error(r, "upload")


def test_complete_with_supabase_unreachable_is_503_storage_unavailable(client, monkeypatch):
    """3SB REQ-524: Supabase down → "Storage unavailable — try again", quickly, nothing written elsewhere."""
    import supa

    c = client({**UP, "received": {"1": {"size": len(BODY)}}})
    monkeypatch.setenv("KKT_SUPABASE_URL", "http://127.0.0.1:9")
    monkeypatch.setenv("KKT_SUPABASE_KEY", "k")
    monkeypatch.setitem(supa._ready, "buckets", True)  # switched on: buckets verified earlier
    supa._clients.clear()
    monkeypatch.setattr(
        supa, "time", SimpleNamespace(sleep=lambda s: None, time=time.time, perf_counter=time.perf_counter)
    )
    puts = []
    monkeypatch.setattr(storage, "_put_stream", lambda *a, **k: puts.append(a))
    t0 = time.perf_counter()
    r = c.post("/api/uploads/u1/complete")
    assert r.status_code == 503 and r.json()["detail"] == "Storage unavailable — try again", r.text
    assert time.perf_counter() - t0 < 5 and not puts
