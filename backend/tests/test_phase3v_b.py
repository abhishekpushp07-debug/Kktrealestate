"""3V-B REQ-722…724 / Q-121: Test storage round-trip per bucket (all pass on a healthy store, 30 runs; a failing step is
named in plain words; no probe left; no usage moves), Owner / Super Admin only; files pointing to the other env."""

import asyncio
import os
import uuid

import requests
from pymongo import MongoClient

from services import storage_test

DB = MongoClient(os.environ["MONGO_URL"])[os.environ.get("KKT_TEST_DB", "kkt_test")]


def test_storage_test_30_runs_all_pass_and_leave_nothing(base_url, admin_headers):
    ledger = DB.storage_ledger.count_documents({})
    for _ in range(30):
        r = requests.post(f"{base_url}/api/admin/ops/storage/test", headers=admin_headers, timeout=30)
        assert r.status_code == 200, r.text
        out = r.json()
        assert out["ok"] is True, out
        assert out["summary"].startswith(f"Storage OK · folder {out['folder']} · app storage ✓")
    names = {b["bucket"] for b in out["buckets"]}
    assert "app storage" in names
    assert DB.storage_ledger.count_documents({}) == ledger  # no usage figure moves
    assert not DB.storage_ledger.find_one({"path": {"$regex": "_healthcheck"}})
    s = requests.get(f"{base_url}/api/admin/ops", headers=admin_headers, timeout=60).json()["supabase_storage"]
    if s.get("configured"):
        assert s["storage_test"]["ok"] is True and "cross_env_count" in s


def test_failing_step_named_in_plain_words_and_probe_removed():
    deleted = []

    async def put():
        return None

    async def get():
        raise OSError("down")

    async def sign():
        return "u"

    async def delete():
        deleted.append(1)

    out = asyncio.run(storage_test._round("kkt-kyc", put, get, sign, delete, b"x"))
    assert out == {**out, "ok": False, "step": "read", "message": "kkt-kyc: could not read back — storage may be down"}
    assert deleted == [1]

    async def bad_get():
        return b"y"

    out = asyncio.run(storage_test._round("kkt-docs", put, bad_get, sign, delete, b"x"))
    assert out["message"] == "kkt-docs: file came back different" and len(deleted) == 2

    async def no_put():
        raise OSError("refused")

    out = asyncio.run(storage_test._round("kkt-media", no_put, get, sign, delete, b"x"))
    assert out["message"] == "kkt-media: could not write" and len(deleted) == 2  # nothing written, nothing to remove


def test_only_owner_or_super_admin(base_url):
    pw = os.environ.get("TEST_PASSWORD") or os.environ["DEMO_PASSWORD"]
    for email in ("sales@kkt.in", "accounts@kkt.in"):
        t = requests.post(f"{base_url}/api/auth/login", json={"email": email, "password": pw}).json()
        h = {"Authorization": f"Bearer {t['access_token']}"}
        assert requests.post(f"{base_url}/api/admin/ops/storage/test", headers=h).status_code == 403, email


def test_files_pointing_to_the_other_environment(base_url, admin_headers):
    fid = f"t3vb-{uuid.uuid4().hex[:8]}"
    cid = DB.users.find_one({"email": "admin@kkt.in"})["company_id"]
    DB.files.insert_one({"id": fid, "company_id": cid, "storage_key": "sb:kkt-media/prod/x/a.png", "is_active": True})
    try:
        r = requests.get(f"{base_url}/api/admin/ops/storage/cross-env", headers=admin_headers).json()
        assert r["other"] == "prod" and r["count"] >= 1
        assert any(i["id"] == fid and i["key"].endswith("prod/x/a.png") for i in r["items"])
    finally:
        DB.files.delete_one({"id": fid})
