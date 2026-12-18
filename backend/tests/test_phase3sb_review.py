"""3SB code-review round: shared-object safety (H1), one migration per deployment (H2), atomic confirm (M1), cache vs
link life (M2), unknown media folder (M3), and the fake's real-world faults (429, partial TUS, expired upload link,
read-after-write delay). Against the local fake Supabase only."""

import asyncio
import hashlib
import json
import os
import subprocess
import sys
import threading
import time
import uuid
from datetime import UTC, datetime, timedelta

import httpx
import pytest
import requests
from pymongo import MongoClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import supa  # noqa: E402
from tests.conftest import BASE, TEST_DB  # noqa: E402
from tests.sample_hosts import PREVIEW_URL  # noqa: E402
from tests.test_phase3sb import _pdf, _png, _sign, _tus  # noqa: E402

DB = MongoClient(os.environ["MONGO_URL"])[TEST_DB]
FAKE = os.environ["KKT_SUPABASE_URL"]
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope="module")
def A():
    r = requests.post(
        f"{BASE}/api/auth/login", json={"email": "admin@kkt.in", "password": os.environ["TEST_PASSWORD"]}, timeout=30
    )
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def _fault(**kw):
    return requests.post(f"{FAKE}/fault", params=kw, timeout=10).json()


def _link(pid):
    from routers.files import _sign as hsign

    co = DB.construction_photos.find_one({"id": pid})["company_id"]
    exp = int(time.time()) + 600
    return f"{BASE}/api/photos/{pid}/img?exp={exp}&c={co}&sig={hsign(f'photo:{co}:{pid}', exp)}"


def _photo(key, legacy=None):
    b = DB.blocks.find_one({}, {"_id": 0, "id": 1, "company_id": 1, "project_id": 1})
    pid = str(uuid.uuid4())
    doc = {"id": pid, "block_id": b["id"], "company_id": b["company_id"], "project_id": b["project_id"], "milestone_seq": 1,
           "storage_key": key, "mime": "image/png", "is_active": True, "visible_to_customers": True,
           "created_at": datetime.now(UTC).isoformat()}  # fmt: skip
    if legacy:
        doc["legacy_storage_key"] = legacy
    DB.construction_photos.insert_one(doc)
    return pid


def test_h1_cleanup_keeps_an_object_a_migrated_photo_still_uses(A):
    """A migrated photo and an abandoned signed upload share one content-hash path: cleanup must not delete it."""
    data = _png(seed=7)
    path = f"preview/t/photo/{uuid.uuid4().hex}.png"
    asyncio.run(supa.put("kkt-media", path, data, "image/png"))
    pid = _photo(f"sb:kkt-media/{path}")
    uid = uuid.uuid4().hex
    old = (datetime.now(UTC) - timedelta(hours=30)).isoformat()
    DB.media_uploads.insert_one({"id": uid, "user_id": "x", "bucket": "kkt-media", "path": path, "state": "signed",
                                 "deduped": False, "created_at": old, "created_at_dt": datetime.now(UTC) - timedelta(hours=30)})  # fmt: skip
    try:
        r = requests.post(f"{BASE}/api/media/cleanup", headers=A, timeout=60)
        assert r.status_code == 200, r.text
        assert asyncio.run(supa.head("kkt-media", path)) is not None, "shared object deleted"
        r = requests.get(_link(pid), allow_redirects=False, timeout=30)
        assert r.status_code == 307 and requests.get(r.headers["location"], timeout=30).content == data
    finally:
        DB.construction_photos.delete_one({"id": pid})
        DB.media_uploads.delete_one({"id": uid})
        asyncio.run(supa.delete("kkt-media", [path]))


def _emergent_keys(n):
    """Originals still on Emergent: unmigrated photos, or the kept legacy key of migrated ones."""
    out = []
    for d in DB.construction_photos.find({}, {"storage_key": 1, "legacy_storage_key": 1}):
        k = d.get("legacy_storage_key") or d["storage_key"]
        if not str(k).startswith("sb:") and k not in out:
            out.append(k)
        if len(out) == n:
            break
    assert len(out) == n, out
    return out


def test_h1_missing_supabase_object_falls_back_to_the_kept_original():
    legacy = _emergent_keys(1)[0]
    pid = _photo(f"sb:kkt-media/preview/t/photo/{uuid.uuid4().hex}.png", legacy=legacy)
    try:
        r = requests.get(_link(pid), allow_redirects=False, timeout=60)
        assert r.status_code == 200 and r.headers["content-type"].startswith("image/"), (r.status_code, r.text[:120])
    finally:
        DB.construction_photos.delete_one({"id": pid})


PROBE = r"""
import asyncio, json, os, sys
sys.path.insert(0, os.environ["HERE"])
from services import media, leader
from db import db
leader.ME = leader.ME + ":" + sys.argv[1]
async def items():
    async for d in db.mig_probe.find({}, {"_id": 0}):
        yield ("mig_probe", d["id"], "storage_key", None, d["storage_key"], "image/png", "photo", None, d.get("created_at"))
media._items = items
out = asyncio.run(media._migration_runner())
print(json.dumps({"ran": out is not None, "copied": (out or {}).get("copied")}))
"""


def _probe_env():
    return {
        **os.environ,
        "DB_NAME": TEST_DB,
        "HERE": HERE,
        "KKT_LEASE_TTL": "3",
        "ERP_PUBLIC_URL": os.environ.get("ERP_PUBLIC_URL", ""),
    }


def test_h2_two_processes_one_migration_and_resume_counts_once(migration_lock):
    src = _emergent_keys(3)
    DB.mig_probe.drop()
    DB.mig_probe.insert_many([{"id": f"p{i}", "storage_key": k} for i, k in enumerate(src)])
    keep = DB.settings.find_one({"key": "media_migration"})
    DB.settings.delete_one({"key": "media_migration"})
    DB.locks.delete_one({"name": "media_migration"})
    try:
        ps = [subprocess.Popen([sys.executable, "-c", PROBE, str(i)], env=_probe_env(), cwd=HERE, stdout=subprocess.PIPE, text=True)
              for i in range(2)]  # fmt: skip
        outs = [json.loads(p.communicate(timeout=180)[0].strip().splitlines()[-1]) for p in ps]
        assert sorted(o["ran"] for o in outs) == [False, True], outs
        rep = DB.settings.find_one({"key": "media_migration"})["value"]
        assert rep["state"] == "done" and rep["copied"] == len(src) and rep["verified"] == len(src), rep
        assert all(d["storage_key"].startswith("sb:") for d in DB.mig_probe.find())
        # a pass cut mid-way (hot reload): report says running with 2 copied; the resumed pass counts each record once
        DB.mig_probe.update_one({"id": "p2"}, {"$set": {"storage_key": src[2]}})
        DB.settings.update_one(
            {"key": "media_migration"}, {"$set": {"value.state": "running", "value.copied": 2, "value.verified": 2}}
        )
        p = subprocess.run(
            [sys.executable, "-c", PROBE, "9"], env=_probe_env(), cwd=HERE, capture_output=True, text=True, timeout=180
        )
        rep = DB.settings.find_one({"key": "media_migration"})["value"]
        assert rep["copied"] == len(src) and rep["already"] == 0 and rep["resumed"] == 1, (rep, p.stderr[-400:])
    finally:
        DB.mig_probe.drop()
        DB.settings.delete_one({"key": "media_migration"})
        if keep:
            DB.settings.insert_one(keep)


def test_m1_concurrent_confirms_make_exactly_one_file_row(A):
    data = _png(seed=11)
    s = _sign(A, "twin.png", data, kind="photo").json()
    assert httpx.put(s["signed_url"], content=data, headers={"Content-Type": s["content_type"]}).status_code == 200
    codes = []

    def go():
        codes.append(
            requests.post(f"{BASE}/api/media/uploads/{s['upload_id']}/confirm", headers=A, timeout=60).status_code
        )

    ts = [threading.Thread(target=go) for _ in range(3)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert sorted(codes) == [201, 404, 404], codes
    up = DB.media_uploads.find_one({"id": s["upload_id"]})
    assert DB.files.count_documents({"id": up["file_id"]}) == 1 and up["state"] == "confirmed"


def test_m2_cache_never_outlives_the_link():
    supa._view_cache[("kkt-media", "a.png", 600, None)] = ("u", time.time() + 40)
    h = supa.cache_header("kkt-media", "a.png", 600, False)["Cache-Control"]
    assert int(h.split("max-age=")[1]) <= 35
    assert supa.cache_header("kkt-kyc", "a.png", 60, True)["Cache-Control"] == "no-store"


def test_m3_unknown_folder_means_no_supabase_routing(monkeypatch):
    monkeypatch.setenv("ERP_PUBLIC_URL", "")
    monkeypatch.setitem(supa._ready, "buckets", True)
    assert supa.env_name() is None and not supa.routing_on()
    with pytest.raises(supa.Unavailable):
        supa.object_path("c", "photo", "ab" * 32, "png")


def test_preview_never_touches_prod_folder(monkeypatch):
    monkeypatch.setenv("ERP_PUBLIC_URL", PREVIEW_URL)
    for call in (lambda: supa.put("kkt-media", "prod/c/photo/a.png", b"x", "image/png"),
                 lambda: supa.delete("kkt-media", ["prod/c/photo/a.png"]),
                 lambda: supa.list_prefix("kkt-media", "prod/"),
                 lambda: supa.sign_upload("kkt-media", "prod/c/photo/a.png")):  # fmt: skip
        with pytest.raises(supa.WrongFolder):
            asyncio.run(call())


def test_fake_429_retry_after_is_honoured_and_bounded():
    path = f"preview/t/photo/{uuid.uuid4().hex}.png"
    asyncio.run(supa.put("kkt-media", path, _png(seed=3), "image/png"))
    try:
        _fault(n429=2, retry_after=1, scope=path)
        t0 = time.time()
        assert asyncio.run(supa.head("kkt-media", path)) is not None
        assert 0.9 <= time.time() - t0 < 10  # waited for Retry-After (1 s), not the 0.15 s backoff
        _fault(n429=50, retry_after=30, scope=path)
        t0 = time.time()
        with pytest.raises(Exception):  # noqa: B017 — gives up, bounded
            asyncio.run(supa.head("kkt-media", path))
        assert time.time() - t0 < 30
    finally:
        _fault(n429=0, retry_after=1, scope="")
        asyncio.run(supa.delete("kkt-media", [path]))


def test_fake_partial_tus_resumes_from_server_offset(A):
    data = _pdf(n=supa.TUS_MIN + 4096)
    s = _sign(A, "big.pdf", data, kind="document").json()
    assert s["mode"] == "tus", s
    _fault(tus_cut=1000, scope=hashlib.sha256(data).hexdigest())  # the first PATCH lands only 1000 bytes
    try:
        _tus(s, data, drop_after=0)
    finally:
        _fault(tus_cut=0, scope="")
    r = requests.post(f"{BASE}/api/media/uploads/{s['upload_id']}/confirm", headers=A, timeout=60)
    assert r.status_code == 201, r.text


def test_fake_expired_upload_link_and_read_after_write_delay(A):
    data = _png(seed=21)
    _fault(up_ttl=1, scope=hashlib.sha256(data).hexdigest())
    try:
        s = _sign(A, "late.png", data, kind="photo").json()
        time.sleep(2)
        assert httpx.put(s["signed_url"], content=data, headers={"Content-Type": s["content_type"]}).status_code >= 400
        r = requests.post(f"{BASE}/api/media/uploads/{s['upload_id']}/confirm", headers=A, timeout=60)
        assert r.status_code == 409 and r.json()["code"] == "UPLOAD_INCOMPLETE"
        assert DB.media_uploads.find_one({"id": s["upload_id"]})["state"] == "signed"  # may be resumed / re-signed
    finally:
        _fault(up_ttl=7200, scope="")
    data = _png(seed=22)
    _fault(visible_ms=1500, scope=hashlib.sha256(data).hexdigest())
    try:
        s = _sign(A, "slow.png", data, kind="photo").json()
        assert httpx.put(s["signed_url"], content=data, headers={"Content-Type": s["content_type"]}).status_code == 200
        first = requests.post(f"{BASE}/api/media/uploads/{s['upload_id']}/confirm", headers=A, timeout=60)
        assert first.status_code == 409, first.text  # not visible yet: try again, nothing half-made
        time.sleep(2)
        assert (
            requests.post(f"{BASE}/api/media/uploads/{s['upload_id']}/confirm", headers=A, timeout=60).status_code
            == 201
        )
    finally:
        _fault(visible_ms=0, scope="")
