"""Phase 3S: File & media storage — ledger, ≥ 95 % optional-write pause, real-storage guard, dedupe, photo resize,
off-cluster copy policy, System Health line (REQ-464…471)."""

import asyncio
import io
import os
import sys

import pytest
import requests
from pymongo import MongoClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import storage  # noqa: E402
from tests.conftest import BASE, TEST_DB  # noqa: E402
from tests.test_phase_j4_files import _upload  # noqa: E402
from tools import backup as BK  # noqa: E402

DB = MongoClient(os.environ["MONGO_URL"])[TEST_DB]


def _jpeg(w, h, seed=1):
    from PIL import Image

    im = Image.effect_noise((w, h), 60 + seed).convert("RGB")
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=95)
    return buf.getvalue()


def _complete(h, name, data, **meta):
    up = _upload(h, name, data, **meta)
    r = requests.post(f"{BASE}/api/uploads/{up['id']}/complete", headers=h)
    assert r.status_code == 201, r.text
    return r.json()


def test_suite_runs_on_the_fake_storage():
    assert not storage.is_real() and storage.STORAGE_URL.startswith("http://127.0.0.1:")
    assert os.environ["KKT_STORAGE_GUARD"] == "1"


def test_guard_refuses_real_storage(monkeypatch):
    monkeypatch.setattr(storage, "STORAGE_URL", storage.REAL_URL)
    monkeypatch.delenv("KKT_STORAGE_SMOKE", raising=False)
    with pytest.raises(RuntimeError, match="REAL_STORAGE_FORBIDDEN"):
        storage._guard(10)
    monkeypatch.setenv("KKT_STORAGE_SMOKE", "1")
    storage._guard(1024)  # the one explicit ≤ 1 KB smoke check
    with pytest.raises(RuntimeError, match="REAL_STORAGE_FORBIDDEN"):
        storage._guard(1025)


def test_requests_to_real_objstore_fail_the_test():
    with pytest.raises(AssertionError, match="REAL_STORAGE_FORBIDDEN"):
        requests.get(storage.REAL_URL + "/objects/x")


def test_purposes():
    a = storage.APP_NAME
    assert storage.purpose_of(f"{a}/backups/x.gz") == "backup"
    assert storage.purpose_of("uploads/u1/00001.part") == "upload-part"
    assert storage.purpose_of(f"{a}/exports/j.pdf") == "generated"
    assert storage.purpose_of("brochures/p.pdf") == "generated"
    assert storage.purpose_of(f"{a}/project-photos/p/1.jpg") == "photo"
    assert storage.purpose_of(f"{a}/customers/c/1.pdf") == "document"


def test_95_percent_pauses_optional_writes_only(monkeypatch):
    monkeypatch.setattr(storage, "STORAGE_URL", storage.REAL_URL)
    monkeypatch.setattr(storage, "usage_bytes", lambda fresh=False: int(0.96 * storage.QUOTA_BYTES))
    with pytest.raises(storage.StorageFull):
        storage._check_quota(f"{storage.APP_NAME}/backups/a.gz", 10)
    with pytest.raises(storage.StorageFull):
        storage._check_quota(f"{storage.APP_NAME}/exports/a.pdf", 10)
    for keep in ("files/a.pdf", "kyc/a.jpg", "project-photos/p/a.jpg", "customers/c/a.pdf"):
        storage._check_quota(f"{storage.APP_NAME}/{keep}", 10)


def test_every_upload_is_in_the_ledger_and_identical_content_is_stored_once(admin_headers):
    data = b"%PDF-1.4\n" + os.urandom(3000) + b"\n%%EOF"
    a = _complete(admin_headers, "same.pdf", data)
    b = _complete(admin_headers, "same-again.pdf", data)
    assert a["sha256"] == b["sha256"]
    keys = {f["storage_key"] for f in DB.files.find({"id": {"$in": [a["id"], b["id"]]}})}
    assert len(keys) == 1, keys
    rows = list(DB.storage_ledger.find({"sha256": a["sha256"], "purpose": {"$ne": "upload-part"}}))
    assert len(rows) == 1 and rows[0]["real"] is False  # 3SB: uploads now land in (fake) Supabase kkt-docs
    assert rows[0]["provider"] == "supabase" and rows[0]["bucket"] == "kkt-docs" and rows[0]["purpose"] == "document"
    assert rows[0]["store"] == "supabase-test" and rows[0]["by"] not in (None, "system")
    assert DB.storage_ledger.count_documents({"purpose": "upload-part"}) == 0  # R0: parts never reach object storage


def test_big_photo_resized_to_2560_small_photo_kept(admin_headers):
    from PIL import Image

    big = _complete(admin_headers, "big.jpg", _jpeg(4000, 3000, 1))
    assert big["content_type"] == "image/jpeg"
    row = DB.storage_ledger.find_one({"sha256": big["sha256"], "purpose": {"$ne": "upload-part"}})
    assert row["purpose"] == "photo" and row["bytes"] == big["size"]
    url = requests.get(f"{BASE}/api/files/{big['id']}/url", headers=admin_headers).json()["url"]
    raw = requests.get(url if url.startswith("http") else f"{BASE}{url}")
    assert raw.status_code == 200
    with Image.open(io.BytesIO(raw.content)) as im:
        assert max(im.size) == 2560, im.size
    small_data = _jpeg(800, 600, 2)
    small = _complete(admin_headers, "small.jpg", small_data)
    assert small["size"] == len(small_data)


def test_system_health_file_storage_line(admin_headers):
    r = requests.get(f"{BASE}/api/admin/ops", headers=admin_headers)
    assert r.status_code == 200, r.text
    fs = r.json()["file_storage"]
    assert fs["quota_bytes"] == 5 * 1024**3 and fs["tone"] in ("ok", "amber", "red")
    assert any(p["purpose"] == "before 3S (estimate)" for p in fs["by_purpose"])
    assert fs["real_storage"] is False
    assert fs["offsite"]["policy"] in ("weekly", "manual")


class _Coll:
    def __init__(self, doc):
        self.doc = doc

    async def find_one(self, *a, **k):
        return self.doc

    async def update_one(self, *a, **k):
        return None


class _Db:
    def __init__(self, last):
        self.settings = _Coll({"value": last} if last else None)


def test_offsite_policy(monkeypatch):
    m = {"archive": "a.gz", "sha256": "abc", "bytes": 10, "db": "x"}
    monkeypatch.setenv("OFFSITE_BACKUP_SCHEDULE", "manual")
    got = asyncio.run(BK.offsite_if_due(_Db(None), m, "nightly"))
    assert "by hand" in got["skipped"]
    monkeypatch.setenv("OFFSITE_BACKUP_SCHEDULE", "weekly")
    recent = {"copied_at": "2999-01-01T00:00:00+00:00", "sha256": "old"}
    assert "weekly" in asyncio.run(BK.offsite_if_due(_Db(recent), m, "nightly"))["skipped"]
    same = {"copied_at": "2000-01-01T00:00:00+00:00", "sha256": "abc"}
    assert "identical" in asyncio.run(BK.offsite_if_due(_Db(same), m, "start_fresh"))["skipped"]
    assert BK.next_offsite({"copied_at": "2026-01-01T00:00:00+00:00"}).startswith("2026-01-08")
    monkeypatch.setenv("OFFSITE_BACKUP_SCHEDULE", "manual")
    assert BK.next_offsite(None) is None


def test_no_write_path_bypasses_the_storage_module():
    """Q-74: every object write goes through storage.py (so it is in the ledger): no other module talks to the store."""
    import pathlib
    import re

    root = pathlib.Path(__file__).resolve().parent.parent
    bad = []
    for f in root.rglob("*.py"):
        rel = f.relative_to(root).as_posix()
        if rel.startswith(("tests/", "e1_tests/")) or rel in ("storage.py", "tools/fake_storage.py"):
            continue
        txt = f.read_text(errors="ignore")
        if re.search(r"objstore|storage/objects", txt):
            bad.append(rel)
    assert bad == [], bad
