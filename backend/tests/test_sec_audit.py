"""Security audit round: SEC-001 company scope on every media read, SEC-002 KYC links gated + audited + ≤ 60 s,
SEC-003 decompression bomb, SEC-004 prod/ folder guard and fresh-project smoke, hardening (stored type, no dev secret)."""

import asyncio
import os
import struct
import subprocess
import sys
import time
import uuid
import zlib
from datetime import UTC, datetime
from urllib.parse import parse_qs, urlparse

import pytest
import requests
from pymongo import MongoClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import supa  # noqa: E402
from routers.files import _sign as hsign  # noqa: E402
from tests.conftest import BASE, TEST_DB  # noqa: E402
from tests.test_phase3sb import _png, _sign  # noqa: E402

DB = MongoClient(os.environ["MONGO_URL"])[TEST_DB]
FAKE = os.environ["KKT_SUPABASE_URL"]
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CO_B = "co-sec-b"


def _hdr(email):
    r = requests.post(
        f"{BASE}/api/auth/login", json={"email": email, "password": os.environ["TEST_PASSWORD"]}, timeout=30
    )
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture(scope="module")
def A():
    return _hdr("admin@kkt.in")


@pytest.fixture(scope="module")
def other_company():
    """Company B: a tower, a photo, a file (with a variant) and a report book — none readable by company A."""
    now = datetime.now(UTC).isoformat()
    ids = {k: f"sec-{k}-{uuid.uuid4().hex[:8]}" for k in ("block", "photo", "file", "book")}
    DB.blocks.insert_one({"id": ids["block"], "company_id": CO_B, "project_id": "p-b", "name": "B", "is_active": True})
    DB.construction_photos.insert_one({"id": ids["photo"], "block_id": ids["block"], "company_id": CO_B,
                                       "project_id": "p-b", "storage_key": "sb:kkt-media/preview/b/x.png",
                                       "mime": "image/png", "is_active": True, "created_at": now})  # fmt: skip
    DB.files.insert_one({"id": ids["file"], "company_id": CO_B, "kind": "photo", "is_active": True, "created_at": now,
                         "storage_key": "sb:kkt-media/preview/b/f.png", "content_type": "image/png", "filename": "f.png",
                         "variant_names": {"thumb": "sb:kkt-media/preview/b/f.thumb.webp"}})  # fmt: skip
    DB.report_books.insert_one({"id": ids["book"], "company_id": CO_B, "status": "done", "created_at": now})
    yield ids
    DB.blocks.delete_one({"id": ids["block"]})
    DB.construction_photos.delete_one({"id": ids["photo"]})
    DB.files.delete_one({"id": ids["file"]})
    DB.report_books.delete_one({"id": ids["book"]})


def _co_a(A):
    return requests.get(f"{BASE}/api/auth/me", headers=A, timeout=30).json()["company_id"]


def _get(url, H=None):
    return requests.get(
        url if url.startswith("http") else f"{BASE}{url}", headers=H or {}, allow_redirects=False, timeout=30
    )


# ---- SEC-001 ------------------------------------------------------------------------------------------------------
def test_sec001_company_a_cannot_read_company_b_media(A, other_company):
    ids, ca, exp = other_company, _co_a(A), int(time.time()) + 300
    blk, pho, fil, bok = ids["block"], ids["photo"], ids["file"], ids["book"]
    assert _get(f"/api/blocks/{blk}/photos", A).status_code == 404
    # a link signed for company A cannot open company B's records (the route re-checks the company)
    assert _get(f"/api/photos/{pho}/img?exp={exp}&c={ca}&sig={hsign(f'photo:{ca}:{pho}', exp)}").status_code == 404
    assert _get(f"/api/files/{fil}", A).status_code == 404
    assert _get(f"/api/files/{fil}/download?exp={exp}&c={ca}&sig={hsign(f'{ca}:{fil}', exp)}").status_code == 404
    assert _get(f"/api/media/v/{fil}/thumb?exp={exp}&c={ca}&sig={hsign(f'{ca}:{fil}:thumb', exp)}").status_code == 404
    assert _get(f"/api/universal/books/{bok}", A).status_code == 404
    assert (
        _get(f"/api/universal/books/{bok}/dl?exp={exp}&c={ca}&sig={hsign(f'book:{ca}:{bok}', exp)}").status_code == 404
    )
    # and swapping the company in the URL breaks the signature
    assert _get(f"/api/photos/{pho}/img?exp={exp}&c={CO_B}&sig={hsign(f'photo:{ca}:{pho}', exp)}").status_code == 403


def test_sec001_own_block_photos_still_listed(A):
    b = DB.construction_photos.find_one({"is_active": True, "company_id": _co_a(A)}, {"block_id": 1})
    r = _get(f"/api/blocks/{b['block_id']}/photos", A)
    assert r.status_code == 200 and r.json()["items"], r.text
    assert all("&c=" in p["erp_url"] for p in r.json()["items"])


# ---- SEC-002 ------------------------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def kyc_files(A):
    ca, co, now = _co_a(A), f"co-app-sec-{uuid.uuid4().hex[:8]}", datetime.now(UTC).isoformat()
    ids = []
    for kind in ("kyc_pan", "kyc_aadhaar"):
        fid = f"sec-kyc-{uuid.uuid4().hex[:8]}"
        DB.files.insert_one({"id": fid, "company_id": ca, "kind": kind, "is_active": True, "is_sensitive": True,
                             "entity_type": "co_applicant", "entity_id": co, "created_at": now, "filename": f"{kind}.png",
                             "storage_key": f"sb:kkt-kyc/preview/{ca}/kyc/{fid}.png", "content_type": "image/png",
                             "is_image": True, "variant_names": {"thumb": f"sb:kkt-kyc/preview/{ca}/kyc/{fid}.thumb.webp"}})  # fmt: skip
        ids.append(fid)
    yield co, ids
    DB.files.delete_many({"id": {"$in": ids}})


def _exp(url):
    return int(parse_qs(urlparse(url).query)["exp"][0])


def test_sec002_one_audit_row_per_kyc_file_listed_and_links_le_60s(A, kyc_files):
    co, ids = kyc_files
    before = DB.audit_logs.count_documents({"action": "kyc.file_reveal", "entity_id": {"$in": ids}})
    r = _get(f"/api/files?entity_type=co_applicant&entity_id={co}", A)
    assert r.status_code == 200, r.text
    items = [f for f in r.json()["items"] if f["id"] in ids]
    assert len(items) == 2
    after = DB.audit_logs.count_documents({"action": "kyc.file_reveal", "entity_id": {"$in": ids}})
    assert after - before == 2, (before, after)
    now = time.time()
    for f in items:
        assert f["url"] and _exp(f["url"]) - now <= 61
        for v in (f.get("variants") or {}).values():
            assert _exp(v) - now <= 61


def test_sec002_kyc_variant_link_longer_than_60s_or_expired_is_refused(A, kyc_files):
    ca, fid = _co_a(A), kyc_files[1][0]
    long = int(time.time()) + 900
    assert _get(f"/api/media/v/{fid}/thumb?exp={long}&c={ca}&sig={hsign(f'{ca}:{fid}:thumb', long)}").status_code == 403
    gone = int(time.time()) - 1  # a 60 s link, 61 s later
    assert _get(f"/api/media/v/{fid}/thumb?exp={gone}&c={ca}&sig={hsign(f'{ca}:{fid}:thumb', gone)}").status_code == 403


def test_sec002_non_reveal_user_gets_no_kyc_link(kyc_files):
    co, ids = kyc_files
    for email in ("employee@kkt.in", "sales@kkt.in"):
        r = _get(f"/api/files?entity_type=co_applicant&entity_id={co}", _hdr(email))
        if r.status_code == 403:
            continue
        for f in r.json()["items"]:
            assert f["locked"] is True and not f.get("url") and not f.get("variants"), f


def test_sec002_kyc_redirect_is_no_store(A, kyc_files):
    ca, fid = _co_a(A), kyc_files[1][0]
    exp = int(time.time()) + 50
    r = _get(f"/api/files/{fid}/download?exp={exp}&c={ca}&sig={hsign(f'{ca}:{fid}', exp)}")
    if r.status_code == 307:
        assert r.headers["cache-control"] == "no-store"


# ---- SEC-003 ------------------------------------------------------------------------------------------------------
def _png_header(w, h):
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(b"\0" * 64))
    )


def test_sec003_oversize_dimensions_refused_from_the_header():
    from routers.files import MAX_PIXELS, ApiError, check_pixels

    check_pixels(_png_header(8160, 6120))  # a 50 MP camera frame passes
    with pytest.raises(ApiError) as e:
        check_pixels(_png_header(30000, 30000))  # 900 MP bomb: refused without a decode
    assert e.value.status_code == 422 and str(MAX_PIXELS // 1_000_000) in str(e.value.detail)


def test_sec003_oversize_upload_rejected_at_confirm(A):
    data = _png_header(20000, 20000)
    s = _sign(A, "bomb.png", data, kind="photo").json()
    requests.put(s["signed_url"], data=data, headers={"Content-Type": "image/png"}, timeout=30)
    c = requests.post(f"{BASE}/api/media/uploads/{s['upload_id']}/confirm", headers=A, timeout=30)
    assert c.status_code == 422 and "IMAGE_TOO_LARGE" in c.text, c.text


# ---- SEC-004 ------------------------------------------------------------------------------------------------------
def test_sec004_preview_process_never_touches_prod_folder():
    assert supa.env_name() == "preview"
    for call in (
        lambda: supa.put("kkt-media", "prod/x/y.png", b"x", "image/png"),
        lambda: supa.delete("kkt-media", ["prod/x/y.png"]),
        lambda: supa.list_prefix("kkt-media", "prod/"),
        lambda: supa.sign_upload("kkt-media", "prod/x/y.png"),
    ):
        with pytest.raises(supa.WrongFolder):
            asyncio.run(call())
    asyncio.run(supa.list_prefix("kkt-media", "preview/"))  # own folder: fine


def test_sec004_fresh_project_smoke_never_runs_under_the_guard():
    from services import media

    assert os.environ.get("KKT_STORAGE_GUARD") == "1"
    assert asyncio.run(media._fresh_project_smoke()) is False


# ---- hardening ----------------------------------------------------------------------------------------------------
def test_stored_content_type_is_the_detected_magic_type(A):
    data = _png(seed=41)
    s = _sign(A, "looks.png", data, kind="photo").json()
    assert (
        requests.put(s["signed_url"], data=data, headers={"Content-Type": "image/jpeg"}, timeout=30).status_code == 200
    )
    c = requests.post(f"{BASE}/api/media/uploads/{s['upload_id']}/confirm", headers=A, timeout=30)
    assert c.status_code == 201, c.text
    h = asyncio.run(supa.head(s["bucket"], s["object_name"]))
    assert h and h["content_type"].startswith("image/png"), h


def test_no_builtin_file_link_secret():
    env = {**os.environ, "JWT_SECRET": ""}
    r = subprocess.run(
        [sys.executable, "-c", "import routers.files"], cwd=HERE, env=env, capture_output=True, text=True
    )
    assert r.returncode != 0 and "JWT_SECRET" in r.stderr, r.stderr[-300:]
