"""B4 REQ-973…987, Q-183/186/187: the Supabase copy in parts — split + verified, corrupt part named, failure retried,
storage 75 / 90 %, adaptive prune (≥ 2 verified, never newer than the newest verified), 30-day prune, plan defaults,
own-environment folder only, freshness from the last verified copy, Back up now single-flight + progress + links."""

import asyncio
import hashlib
import os
import time
from datetime import UTC, datetime, timedelta

import pytest
import requests
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

import supa
from services import backup_offsite as off
from services import backup_py

TEST_DB = os.environ.get("KKT_TEST_DB", "kkt_test")
DB = MongoClient(os.environ["MONGO_URL"])[TEST_DB]
TAG = "tb4-"


class MemStore:
    """In-memory Supabase stand-in for the lab fault tests (nothing reaches any real project)."""

    def __init__(self, fail=None):
        self.o, self.fail, self.flip = {}, fail, None

    def put_file(self, path, f, size):
        if self.fail:
            raise self.fail
        f.seek(0)
        self.o[path] = f.read()
        assert len(self.o[path]) == size

    async def put(self, path, data):
        self.o[path] = data

    def iter(self, path):
        b = bytearray(self.o[path])
        if self.flip == path:
            b[len(b) // 2] ^= 0xFF
        yield bytes(b)

    async def get(self, path):
        return self.o[path]

    async def delete(self, paths):
        for p in paths:
            self.o.pop(p, None)


def _go(monkeypatch, fn):
    async def run():
        c = AsyncIOMotorClient(os.environ["MONGO_URL"])
        monkeypatch.setattr(off, "db", c[TEST_DB])
        monkeypatch.setattr(backup_py, "db", c[TEST_DB])
        try:
            return await fn()
        finally:
            c.close()

    return asyncio.run(run())


@pytest.fixture
def dumped(monkeypatch):
    async def on():
        return True

    monkeypatch.setattr(__import__("services.media", fromlist=["x"]), "ensure_routing", on)
    d = backup_py.dump(DB)
    yield d
    os.unlink(d["path"])
    DB.storage_ledger.delete_many({"path": {"$regex": f"^sb:kkt-docs/preview/_backups/x/{TAG}"}})
    DB.backup_runs.delete_many({"id": {"$regex": f"^{TAG}"}})


def _copy(monkeypatch, d, store, rid=f"{TAG}r1", used=0):
    async def u():
        return used

    monkeypatch.setattr(off, "used_bytes", u)
    man = {"counts": d["counts"], "sha256": d["sha256"], "size": d["size"]}
    return _go(monkeypatch, lambda: off.copy(d, man, "preview", "x", rid, None, store))


def test_split_into_parts_and_verified(monkeypatch, dumped):
    monkeypatch.setenv("SUPABASE_BACKUP_PART_MB", "0.25")
    s = MemStore()
    sec = _copy(monkeypatch, dumped, s)
    assert sec["state"] == "ok" and sec["verified"] is True, sec
    lim = off.part_limit()
    assert lim == 262144 and sec["n_parts"] == -(-dumped["size"] // lim) > 1
    assert all(p["size"] <= lim and p["path"].startswith(f"preview/_backups/x/{TAG}r1/") for p in sec["parts"])
    whole = b"".join(s.o[p["path"]] for p in sec["parts"])
    assert hashlib.sha256(whole).hexdigest() == dumped["sha256"] and f"preview/_backups/x/{TAG}r1/manifest.json" in s.o
    rows = DB.storage_ledger.count_documents({"path": {"$regex": f"^sb:kkt-docs/preview/_backups/x/{TAG}r1/"}})
    assert rows == sec["n_parts"]


def test_part_limit_is_45_mb_or_the_plan_file_limit(monkeypatch):
    monkeypatch.delenv("SUPABASE_BACKUP_PART_MB", raising=False)
    monkeypatch.setenv("SUPABASE_FILE_LIMIT_MB", "50")
    assert off.part_limit() == 45 << 20
    monkeypatch.setenv("SUPABASE_FILE_LIMIT_MB", "20")
    assert off.part_limit() == 20 << 20


def test_corrupt_part_is_named_and_not_verified(monkeypatch, dumped):
    monkeypatch.setenv("SUPABASE_BACKUP_PART_MB", "0.25")
    s = MemStore()
    s.flip = f"preview/_backups/x/{TAG}r1/part-0002.part"
    sec = _copy(monkeypatch, dumped, s)
    assert sec["state"] == "failed" and sec["verified"] is False
    assert sec["reason"].startswith(f"part 2 of {sec['n_parts']} SHA-256 differs"), sec["reason"]
    assert not s.o, "a failed copy's parts are removed"
    assert not DB.storage_ledger.count_documents({"path": {"$regex": f"^sb:kkt-docs/preview/_backups/x/{TAG}"}})


def test_bad_key_fails_loud(monkeypatch, dumped):
    sec = _copy(monkeypatch, dumped, MemStore(fail=supa.Unavailable("auth 401")))
    assert sec["state"] == "failed" and "Unavailable" in sec["reason"]


def test_storage_75_amber_and_90_skip(monkeypatch, clean_runs, dumped):
    plan = supa.plan_bytes()
    sec = _copy(monkeypatch, dumped, MemStore(), used=int(plan * 0.80))
    assert sec["state"] == "ok" and sec["storage_warn"] == "Supabase storage 80% full"
    sec = _copy(monkeypatch, dumped, MemStore(), used=int(plan * 0.92))
    assert sec["state"] == "skipped" and sec["reason"] == "storage 92% full"


def test_failed_supabase_copy_is_retried_within_the_hour(monkeypatch):
    calls = []

    async def fake_run(why, *a, **k):
        return {"verified": True, "secondary": {"state": "failed"}}

    async def fake_sec(r, why):
        calls.append(why)
        return r | {"secondary": {"state": "ok" if len(calls) == 2 else "failed"}}

    async def no_prune(*a, **k):
        return 0

    monkeypatch.setattr(backup_py, "run", fake_run)
    monkeypatch.setattr(backup_py, "run_secondary", fake_sec)
    monkeypatch.setattr(backup_py, "prune", no_prune)
    monkeypatch.setattr(backup_py, "RETRY_S", 0)
    date = datetime.now(UTC).astimezone(backup_py.IST).strftime("%Y-%m-%d")
    DB.locks.delete_one({"name": f"backup:{date}"})
    try:
        r = _go(monkeypatch, backup_py.nightly)
        assert calls == ["Supabase retry 1", "Supabase retry 2"] and r["secondary"]["state"] == "ok"
        assert backup_py.RETRIES * 15 * 60 <= 3600  # the real spacing: 3 × 15 min, within the hour
    finally:
        DB.locks.delete_one({"name": f"backup:{date}"})


def _runs(days: list[int], verified=True):
    now = datetime.now(UTC)
    rows = []
    for n in days:
        rid = f"{TAG}d{n:02d}"
        path = f"preview/_backups/x/{rid}/part-0001.part"
        sec = {"verified": verified, "state": "ok" if verified else "failed", "manifest": f"preview/_backups/x/{rid}/m"}
        sec["parts"] = [{"n": 1, "path": path, "size": 100, "sha256": "x"}]
        rows.append({"id": rid, "at": (now - timedelta(days=n)).isoformat(), "pruned": False, "secondary": sec})
        DB.storage_ledger.insert_one({"path": supa.key("kkt-docs", path), "bytes": 100, "provider": "supabase"})
    DB.backup_runs.insert_many(rows)


@pytest.fixture
def clean_runs():
    DB.backup_runs.update_many({"secondary.verified": True}, {"$set": {"secondary.tb4_hidden": True}})
    hidden = [r["id"] for r in DB.backup_runs.find({"secondary.tb4_hidden": True}, {"id": 1})]
    DB.backup_runs.update_many({"id": {"$in": hidden}}, {"$set": {"secondary.verified": "tb4"}})
    yield
    DB.backup_runs.delete_many({"id": {"$regex": f"^{TAG}"}})
    DB.storage_ledger.delete_many({"path": {"$regex": f"^sb:kkt-docs/preview/_backups/x/{TAG}"}})
    DB.backup_runs.update_many({"id": {"$in": hidden}}, {"$set": {"secondary.verified": True}})
    DB.backup_runs.update_many({"id": {"$in": hidden}}, {"$unset": {"secondary.tb4_hidden": 1}})


def test_adaptive_prune_keeps_two_verified_and_never_the_newest(monkeypatch, clean_runs):
    _runs([1, 2, 3, 4, 5])
    s = MemStore()
    used, gone = _go(monkeypatch, lambda: off.make_room(s, 10**9, 10**9, 10**9))  # always above 75 %
    assert gone == [f"{TAG}d05", f"{TAG}d04", f"{TAG}d03"]  # oldest first, stops at 2 verified
    assert used == 10**9 - 300
    left = {r["id"] for r in DB.backup_runs.find({"id": {"$regex": f"^{TAG}"}, "secondary.pruned": {"$ne": True}})}
    assert left == {f"{TAG}d01", f"{TAG}d02"}
    assert DB.storage_ledger.count_documents({"path": {"$regex": f"^sb:kkt-docs/preview/_backups/x/{TAG}"}}) == 2
    assert _go(monkeypatch, lambda: off.make_room(s, 10, 0, 10**9))[1] == []  # room enough → nothing pruned


def test_30_day_prune_only_with_a_newer_verified_copy(monkeypatch, clean_runs):
    async def nodel(paths):
        return None

    s = MemStore()
    s.delete = nodel
    _runs([31, 32])
    _runs([1], verified=False)
    cut = (datetime.now(UTC) - timedelta(days=30)).isoformat()
    assert _go(monkeypatch, lambda: off.prune_old(cut, s)) == 0  # no verified copy newer → nothing removed
    _runs([*range(2, 31)])
    assert _go(monkeypatch, lambda: off.prune_old(cut, s)) == 2
    assert _go(monkeypatch, off.kept_days) == 30


def test_plan_defaults_production_100_preview_1(monkeypatch):
    monkeypatch.delenv("SUPABASE_PLAN_GB", raising=False)
    monkeypatch.setenv("ERP_PUBLIC_URL", "https://billpe.com")
    assert supa.plan_gb() == (100.0, "default for production") and supa.plan_bytes() == 100 * 1024**3
    monkeypatch.setenv("ERP_PUBLIC_URL", "https://hindu-oa2-preview--14w2803g.preview.emergentagent.com")
    assert supa.plan_gb() == (1.0, "default for preview")
    monkeypatch.setenv("SUPABASE_PLAN_GB", "5")
    assert supa.plan_gb() == (5.0, "set by SUPABASE_PLAN_GB")


def test_q187_parts_only_in_the_own_environment_folder(monkeypatch):
    monkeypatch.setenv("ERP_PUBLIC_URL", "https://hindu-oa2-preview--14w2803g.preview.emergentagent.com")
    for fn in (lambda: supa.put_file_sync("kkt-docs", "prod/_backups/d/r/part-0001.part", None, "application/gzip", 1),
               lambda: asyncio.run(supa.delete("kkt-docs", ["prod/_backups/d/r/manifest.json"]))):  # fmt: skip
        with pytest.raises(supa.WrongFolder):
            fn()
    monkeypatch.setenv("ERP_PUBLIC_URL", "https://billpe.com")
    with pytest.raises(supa.WrongFolder):
        supa.put_file_sync("kkt-docs", "preview/_backups/d/r/part-0001.part", None, "application/gzip", 1)
    monkeypatch.setenv("SUPABASE_PREVIEW_PROJECT_REF", supa.project_ref() or "x")
    monkeypatch.setenv("KKT_SUPABASE_URL", f"https://{supa.project_ref() or 'x'}.supabase.co")
    assert supa.dormant() and not supa.active()  # production holding the preview project's keys writes nothing


def test_q183_freshness_counts_only_verified_copies(monkeypatch, clean_runs):
    from routers import ops

    now = datetime.now(UTC)
    ok = {"verified": True, "state": "ok", "at": (now - timedelta(hours=20)).isoformat(), "size": 1, "n_parts": 1}
    DB.backup_runs.insert_many([
        {"id": f"{TAG}q1", "at": ok["at"], "secondary": ok},
        {"id": f"{TAG}q2", "at": now.isoformat(), "secondary": {"verified": False, "state": "failed", "reason": "x"}},
    ])  # fmt: skip

    async def st():
        c = AsyncIOMotorClient(os.environ["MONGO_URL"])
        monkeypatch.setattr(ops, "db", c[TEST_DB])
        monkeypatch.setattr(off, "db", c[TEST_DB])
        try:
            return await ops._offsite_status()
        finally:
            c.close()

    s = asyncio.run(st())
    assert 19.9 <= s["age_h"] <= 20.1 and s["stale"] is False and s["last"]["id"] == f"{TAG}q1"
    DB.backup_runs.update_one({"id": f"{TAG}q1"}, {"$set": {"secondary.at": (now - timedelta(hours=27)).isoformat()}})
    assert asyncio.run(st())["stale"] is True


def test_back_up_now_single_flight_progress_and_links(base_url, admin_headers):
    for _ in range(240):  # another test's backup (3V-A "Download backup now") may be running on a parallel worker
        r = requests.post(f"{base_url}/api/admin/backup/supabase-now", headers=admin_headers)
        if r.status_code != 409:
            break
        time.sleep(0.5)
    assert r.status_code == 202, r.text
    rid = r.json()["id"]
    again = requests.post(f"{base_url}/api/admin/backup/supabase-now", headers=admin_headers)
    assert again.status_code == 409 and again.json()["detail"] == "A backup is already running"
    seen = set()
    for _ in range(240):
        s = requests.get(f"{base_url}/api/admin/backup/now/{rid}", headers=admin_headers).json()
        if s.get("progress"):
            seen.add(s["progress"]["stage"])
        if s["state"] != "running":
            break
        time.sleep(0.5)
    assert s["verified"] is True and s["primary"]["verified"] is True, s
    assert seen, "progress was reported"
    assert DB.audit_logs.find_one({"action": "admin.backup.supabase_now", "entity_id": rid})
    sec = DB.backup_runs.find_one({"id": rid})["secondary"]
    pw = os.environ.get("TEST_PASSWORD") or os.environ["DEMO_PASSWORD"]
    t = requests.post(f"{base_url}/api/auth/login", json={"email": "sales@kkt.in", "password": pw}).json()
    h = {"Authorization": f"Bearer {t['access_token']}"}
    assert requests.post(f"{base_url}/api/admin/backup/supabase-now", headers=h).status_code == 403
    assert requests.get(f"{base_url}/api/admin/backup/supabase/{rid}/links", headers=h).status_code == 403
    assert sec["state"] == "ok" and sec["verified"] is True, sec  # the suite's fake Supabase (routing on)
    assert sec["prefix"].startswith(f"{supa.env_name()}/_backups/")
    links = requests.get(f"{base_url}/api/admin/backup/supabase/{rid}/links", headers=admin_headers).json()
    assert len(links["parts"]) == sec["n_parts"] and links["expires_in"] == 600
    assert not DB.locks.find_one({"name": "backup:now"})
    ops = requests.get(f"{base_url}/api/admin/ops", headers=admin_headers).json()["backup"]
    assert "offsite" in ops and ops["offsite"]["plan"].startswith("plan ")


def test_q187_lab_store_writes_only_preview_folder_of_the_preview_project(monkeypatch):
    from tools.backup_store import DirectStore

    st = DirectStore("https://abcd.supabase.co", "k")
    monkeypatch.setenv("SUPABASE_PREVIEW_PROJECT_REF", "abcd")
    for p in ("prod/_backups/d/r/part-0001.part", "_backups/x", "../prod/x"):
        with pytest.raises(PermissionError):
            st._write_ok(p)
    st._write_ok("preview/_backups/d/drill-x/part-0001.part")
    monkeypatch.setenv("SUPABASE_PREVIEW_PROJECT_REF", "live1")  # keys of another (production) project: refused
    with pytest.raises(PermissionError):
        st._write_ok("preview/_backups/d/drill-x/part-0001.part")


def test_b4r1_running_row_whose_holder_is_gone_is_failed_at_once(base_url, admin_headers):
    """B4-r1: a "running" backup row whose process is gone (no heartbeat for a lease; a pre-heartbeat row older than
    15 min) is marked failed at once on Back up now instead of blocking for 3 h; a live one (fresh heartbeat, or a
    pre-heartbeat row of 5 min) still blocks."""

    def ago(s):
        return (datetime.now(UTC) - timedelta(seconds=s)).isoformat()

    for _ in range(240):  # another test's backup may be running on a parallel worker
        if not DB.backup_runs.find_one({"state": "running", "id": {"$not": {"$regex": "^b4r1-"}}}):
            break
        time.sleep(0.5)
    base = {"state": "running", "verified": False, "pruned": False, "why": "supabase-now"}
    dead = [{**base, "id": "b4r1-dead", "at": ago(600), "holder": "gone-host:1", "beat_at": ago(120)},
            {**base, "id": "b4r1-legacy", "at": ago(20 * 60)}]  # fmt: skip
    live = {**base, "id": "b4r1-live", "at": ago(30), "holder": "other-host:7", "beat_at": ago(5)}
    try:
        DB.backup_runs.insert_many([dict(d) for d in dead] + [dict(live)])
        DB.locks.delete_many({"name": "backup:now"})
        DB.locks.insert_one({"name": "backup:now", "owner": "gone-host:1", "at": ago(600)})
        r = requests.post(f"{base_url}/api/admin/backup/supabase-now", headers=admin_headers)
        assert r.status_code == 409  # the live one still blocks …
        rows = {d["id"]: d for d in DB.backup_runs.find({"id": {"$regex": "^b4r1-"}}, {"_id": 0})}
        assert rows["b4r1-dead"]["state"] == "failed" and "no heartbeat" in rows["b4r1-dead"]["reason"]
        assert rows["b4r1-legacy"]["state"] == "failed" and rows["b4r1-live"]["state"] == "running"
        DB.backup_runs.update_one({"id": "b4r1-live"}, {"$set": {"beat_at": ago(90)}})  # … until its process is gone
        r = requests.post(f"{base_url}/api/admin/backup/supabase-now", headers=admin_headers)
        assert r.status_code == 202, r.text
        rid = r.json()["id"]
        assert DB.backup_runs.find_one({"id": "b4r1-live"})["state"] == "failed"
        for _ in range(240):
            s = requests.get(f"{base_url}/api/admin/backup/now/{rid}", headers=admin_headers).json()
            if s["state"] != "running":
                break
            time.sleep(0.5)
        assert s["verified"] is True, s
        row = DB.backup_runs.find_one({"id": rid})
        for _ in range(40):  # the run writes its final state, then its finally releases the lock (a few ms later)
            if not DB.locks.find_one({"name": "backup:now", "at": row["at"]}):
                break
            time.sleep(0.25)
        assert row["holder"] and row["beat_at"] and not DB.locks.find_one({"name": "backup:now", "at": row["at"]})
    finally:
        DB.backup_runs.delete_many({"id": {"$regex": "^b4r1-"}})


def test_b4r1_legacy_row_of_five_minutes_still_blocks():
    from services import backup_py

    now = datetime.now(UTC)
    row = {"id": "x", "at": (now - timedelta(minutes=5)).isoformat()}
    assert backup_py._gone(row, now) is None
    assert backup_py._gone({**row, "at": (now - timedelta(minutes=16)).isoformat()}, now)
    assert backup_py._gone({"id": "y", "holder": backup_py.ME, "beat_at": now.isoformat()}, now)  # not in this process
