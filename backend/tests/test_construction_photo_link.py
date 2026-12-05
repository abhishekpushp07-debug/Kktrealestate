"""Construction photos open in the ERP while the public website / portal are parked (signed in-app link), and a record
whose file is gone answers a clean 404 and is reported as "missing source" by the Supabase migration."""

import os
import time
import uuid

import requests
from pymongo import MongoClient

from tests.conftest import BASE, TEST_DB

DB = MongoClient(os.environ["MONGO_URL"])[TEST_DB]


def _photo(key: str) -> tuple[str, str]:
    blk = DB.blocks.find_one({"construction_stages.0": {"$exists": True}}, {"id": 1, "project_id": 1, "company_id": 1})
    pid = str(uuid.uuid4())
    DB.construction_photos.insert_one(
        {
            "id": pid,
            "company_id": blk.get("company_id") or DB.companies.find_one({})["id"],
            "project_id": blk["project_id"],
            "block_id": blk["id"],
            "milestone_seq": 1,
            "storage_key": key,
            "mime": "image/jpeg",
            "is_active": True,
            "visible_to_customers": False,
            "created_at": "2026-05-01T10:00:00+00:00",
        }  # fmt: skip
    )
    return pid, blk["id"]


def test_in_app_link_hidden_photo_and_missing_source(admin_headers):
    pid, bid = _photo(f"construction/x/{uuid.uuid4().hex}/1/gone.jpg")
    try:
        items = requests.get(f"{BASE}/api/blocks/{bid}/photos", headers=admin_headers, timeout=30).json()["items"]
        me = next(p for p in items if p["id"] == pid)
        assert "storage_key" not in me and me["erp_url"].startswith(f"/api/photos/{pid}/img?exp=")
        r = requests.get(f"{BASE}{me['erp_url']}&size=thumb", timeout=30)
        assert r.status_code == 404 and r.json()["code"] == "PHOTO_SOURCE_MISSING"
        bad = me["erp_url"].replace("sig=", "sig=0")
        assert requests.get(f"{BASE}{bad}", timeout=30).status_code == 403
        good = next((p for p in items if p["id"] != pid and "seed-" in (p.get("url") or "") + p["id"]), None) or next(
            (p for p in items if p["id"] != pid), None
        )
        if good:
            r = requests.get(f"{BASE}{good['erp_url']}", allow_redirects=False, timeout=30)
            assert r.status_code in (200, 307, 404)  # Emergent bytes / Supabase redirect / not in this test store
    finally:
        DB.construction_photos.delete_one({"id": pid})


def test_migration_reports_missing_source_and_finishes(admin_headers, migration_lock):
    pid, _ = _photo(f"construction/x/{uuid.uuid4().hex}/1/gone.jpg")
    try:
        for _ in range(3):
            r = requests.post(f"{BASE}/api/media/migrate", headers=admin_headers, timeout=30)
            end = time.time() + 120
            while time.time() < end:
                rep = requests.get(f"{BASE}/api/media/migrate", headers=admin_headers, timeout=30).json()
                if rep.get("state") == "done":
                    break
                time.sleep(0.5)
            if r.status_code == 202 and any(f["id"] == pid for f in rep["failed"]):
                break
        f = next(f for f in rep["failed"] if f["id"] == pid)
        assert f["why"] == "missing source" and rep["missing_source"] >= 1 and rep["state"] == "done"
        assert not DB.construction_photos.find_one({"id": pid})["storage_key"].startswith("sb:")
    finally:
        DB.construction_photos.delete_one({"id": pid})


def test_supabase_photo_redirects_to_signed_link_and_missing_is_clean():
    """Supabase photos: the staff link redirects (307) to a short-lived signed URL, no proxying; gone → 404."""
    import asyncio

    import supa
    from tools.supa_real_smoke import PNG

    path = f"preview/t/photo/{uuid.uuid4().hex}.png"
    asyncio.run(supa.put("kkt-media", path, PNG, "image/png"))
    pid, bid = _photo(f"sb:kkt-media/{path}")
    co = DB.construction_photos.find_one({"id": pid})["company_id"]
    gone, _ = _photo(f"sb:kkt-media/preview/t/photo/{uuid.uuid4().hex}.png")
    try:
        from routers.files import _sign

        for p, want in ((pid, 307), (gone, 404)):
            exp = int(time.time()) + 600
            r = requests.get(
                f"{BASE}/api/photos/{p}/img?exp={exp}&c={co}&sig={_sign(f'photo:{co}:{p}', exp)}",
                allow_redirects=False,
                timeout=30,
            )
            assert r.status_code == want, (p, r.status_code, r.text[:200])
            if want == 307:
                assert "/object/sign/kkt-media/" in r.headers["location"]
                assert requests.get(r.headers["location"], timeout=30).content == PNG
            else:
                assert r.json()["code"] == "PHOTO_SOURCE_MISSING"
    finally:
        DB.construction_photos.delete_many({"id": {"$in": [pid, gone]}})
        asyncio.run(supa.delete("kkt-media", [path]))
