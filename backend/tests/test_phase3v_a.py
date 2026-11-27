"""3V-A REQ-735…741: Python backup — verified copy, counts = DB, download link + audit, one per night across copies,
retry within the hour, 30-day prune of both copies, second-copy rules, temp file never in the app folder."""

import asyncio
import gzip
import hashlib
import io
import os
import time
from datetime import UTC, datetime, timedelta

import bson
import pytest
import requests
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

from services import backup_py

TEST_DB = os.environ.get("KKT_TEST_DB", "kkt_test")
DB = MongoClient(os.environ["MONGO_URL"])[TEST_DB]


@pytest.fixture(scope="module")
def made(base_url, admin_headers):
    r = requests.post(f"{base_url}/api/admin/backup/now", headers=admin_headers)
    assert r.status_code == 202, r.text
    rid = r.json()["id"]
    for _ in range(120):
        s = requests.get(f"{base_url}/api/admin/backup/now/{rid}", headers=admin_headers).json()
        if s["state"] != "running":
            return s | {"_seen_at": time.time()}  # when the Owner got the link (later tests run after a delay)
        time.sleep(1)
    raise AssertionError("backup did not finish in 120 s")


def test_backup_verified_with_counts_equal_to_db(made):
    assert made["state"] == "done" and made["verified"] is True, made
    assert made["primary"]["verified"] is True
    assert made["secondary"]["state"] in ("off", "ok", "amber")  # the suite runs with Supabase guarded
    run = DB.backup_runs.find_one({"id": made["id"]})
    for c, n in run["db_counts"].items():  # counted just before its stream; a write in between is listed as drift
        assert run["counts"][c] == n or run["db_drift"][c] == [n, run["counts"][c]], c
    assert sum(run["counts"].values()) == run["total"] and set(run["counts"]) <= set(DB.list_collection_names())
    assert "refresh_tokens" not in run["counts"] and "login_events" not in run["counts"]
    st = DB.settings.find_one({"key": "backup_status"})["value"]
    assert st["id"] == made["id"] and st["verified"] is True


def test_download_link_streams_the_verified_archive_and_audits(base_url, made):
    run = DB.backup_runs.find_one({"id": made["id"]})
    assert DB.audit_logs.find_one({"action": "admin.backup.download", "entity_id": made["id"]})
    r = requests.get(f"{base_url}{made['url']}")
    assert r.status_code == 200, r.text
    assert hashlib.sha256(r.content).hexdigest() == run["sha256"]
    frames = list(bson.decode_file_iter(gzip.GzipFile(fileobj=io.BytesIO(r.content))))
    assert len(frames) == run["total"]
    bad = made["url"].replace("sig=", "sig=0")
    assert requests.get(f"{base_url}{bad}").status_code == 403


def test_backup_needs_permission(base_url, made):
    """Owner / admin.data.backup only, end to end: start, status and the signed link; a link dies after 15 min."""
    from services import signing

    pw = os.environ.get("TEST_PASSWORD") or os.environ["DEMO_PASSWORD"]
    for email in ("sales@kkt.in", "accounts@kkt.in", "projectadmin@kkt.in"):
        t = requests.post(f"{base_url}/api/auth/login", json={"email": email, "password": pw}).json()
        h = {"Authorization": f"Bearer {t['access_token']}"}
        assert requests.post(f"{base_url}/api/admin/backup/now", headers=h).status_code == 403, email
        assert requests.get(f"{base_url}/api/admin/backup/now/{made['id']}", headers=h).status_code == 403, email
    assert 890 <= made["expires_at"] - made["_seen_at"] <= 900  # the link the Owner got lives 15 minutes
    rid = made["id"]
    old = int(time.time()) - 1  # a correctly signed link whose 15 minutes are over
    r = requests.get(f"{base_url}/api/admin/backup/dl/{rid}?exp={old}&sig={signing.sign('backup.' + rid, old)}")
    assert r.status_code == 403
    later = int(time.time()) + 900  # a signature for a different backup id can't open this one
    other = signing.sign("backup.someone-else", later)
    assert requests.get(f"{base_url}/api/admin/backup/dl/{rid}?exp={later}&sig={other}").status_code == 403
    assert requests.get(f"{base_url}/api/admin/backup/dl/{rid}").status_code == 403  # no signature at all


def test_temp_file_never_in_app_folder():
    d = backup_py.dump(DB)
    try:
        assert not os.path.abspath(d["path"]).startswith("/app") and d["path"].startswith(backup_py.tmp_dir())
        assert backup_py.frame_counts(d["path"]) == {c: n for c, n in d["counts"].items() if n}
    finally:
        os.unlink(d["path"])


def test_secondary_plan_rules():
    mb = 1 << 20
    assert backup_py.secondary_plan(False, 0, 100, 1, 50 * mb)[0] == "off"
    assert backup_py.secondary_plan(True, 81, 100, 1, 50 * mb)[0] == "amber"
    assert backup_py.secondary_plan(True, 80, 100, 1, 50 * mb)[0] == "write"
    assert backup_py.secondary_plan(True, 0, 100, 51 * mb, 50 * mb)[0] == "amber"


def _with_db(monkeypatch, coro_fn):
    async def go():
        c = AsyncIOMotorClient(os.environ["MONGO_URL"])
        monkeypatch.setattr(backup_py, "db", c[TEST_DB])
        try:
            return await coro_fn()
        finally:
            c.close()

    return asyncio.run(go())


def test_one_backup_per_night_and_retry_within_the_hour(monkeypatch):
    date = datetime.now(UTC).astimezone(backup_py.IST).strftime("%Y-%m-%d")
    DB.locks.delete_one({"name": f"backup:{date}"})
    calls = []

    async def fake_run(why, *a, **k):
        calls.append(why)
        return {"verified": len(calls) >= 3}

    async def no_prune(*a, **k):
        return 0

    monkeypatch.setattr(backup_py, "run", fake_run)
    monkeypatch.setattr(backup_py, "prune", no_prune)
    monkeypatch.setattr(backup_py, "RETRY_S", 0)
    try:
        first = _with_db(monkeypatch, backup_py.nightly)
        second = _with_db(monkeypatch, backup_py.nightly)  # a second copy of the app, same night
        assert first == {"verified": True} and calls == ["nightly", "retry 1", "retry 2"]
        assert "already taken" in second["skipped"] and len(calls) == 3
    finally:
        DB.locks.delete_one({"name": f"backup:{date}"})


def test_prune_both_copies_after_30_days(monkeypatch):
    now = datetime.now(UTC)
    rows = [
        {"id": "t3va-old", "at": (now - timedelta(days=31)).isoformat(), "pruned": False},
        {"id": "t3va-new", "at": (now - timedelta(days=5)).isoformat(), "pruned": False},
    ]
    for r in rows:
        r["primary"] = {"path": f"kkt-erp/backups/x/{r['id']}.bson.gz", "manifest": f"m-{r['id']}"}
        r["secondary"] = {"path": f"preview/_backups/{r['id']}.bson.gz", "manifest": f"s-{r['id']}"}
    DB.backup_runs.insert_many([dict(r) for r in rows])
    gone = []

    async def del_obj(p):
        gone.append(p)

    async def del_sb(bucket, paths):
        gone.extend(f"{bucket}:{p}" for p in paths)

    monkeypatch.setattr(backup_py.storage, "delete_object", del_obj)
    monkeypatch.setattr(backup_py.supa, "delete", del_sb)
    try:
        assert _with_db(monkeypatch, lambda: backup_py.prune(now)) >= 1
        assert "kkt-erp/backups/x/t3va-old.bson.gz" in gone and "kkt-docs:preview/_backups/t3va-old.bson.gz" in gone
        assert not any("t3va-new" in g for g in gone)
        assert DB.backup_runs.find_one({"id": "t3va-old"})["pruned"] is True
        assert DB.backup_runs.find_one({"id": "t3va-new"})["pruned"] is False
    finally:
        DB.backup_runs.delete_many({"id": {"$in": ["t3va-old", "t3va-new"]}})
