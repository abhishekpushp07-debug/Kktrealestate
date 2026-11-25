"""3V-D r1: HEIC on every photo surface (construction strip, project photos, stage gallery) and no Supabase dormancy —
prod-simulations: fresh backend → first request is a portal file open → 200; fresh process, no request at all → the
backup writes both copies; a fork (own copied DB, same .env) never verifies and never touches the storage."""

import io
import json
import os
import secrets
import subprocess
import sys
import time
import uuid

import pytest
import requests
from pymongo import MongoClient

from tests.test_phase3v_d import _heic, _portal

DB = MongoClient(os.environ["MONGO_URL"])[os.environ.get("KKT_TEST_DB", "kkt_test")]
HERE = os.path.join(os.path.dirname(__file__), "..")
pytestmark = pytest.mark.load_sensitive


def _wait_variants(fid):
    for _ in range(60):
        f = DB.files.find_one({"id": fid}, {"_id": 0})
        if f.get("variants_state") in ("ready", "failed", "original_only"):
            return f
        time.sleep(0.5)
    return f


def test_heic_on_the_construction_strip(base_url, admin_headers):
    blk = DB.blocks.find_one({"milestones.status": "Completed"}, {"_id": 0})
    seq = next(m["seq"] for m in blk["milestones"] if m["status"] == "Completed")
    data = _heic()
    r = requests.post(
        f"{base_url}/api/blocks/{blk['id']}/milestones/{seq}/photos",
        files=[("files", ("IMG_0001.HEIC", data, "application/octet-stream"))],  # desktop pickers send no HEIC type
        headers=admin_headers,
        timeout=60,
    )
    assert r.status_code in (200, 201), r.text
    m = DB.construction_photos.find_one({"block_id": blk["id"], "size": len(data)}, {"_id": 0}, sort=[("_id", -1)])
    assert m["mime"] == "image/heic" and m["display_key"] and m["display_mime"] == "image/jpeg"
    lst = requests.get(f"{base_url}/api/blocks/{blk['id']}/photos", headers=admin_headers, timeout=30)
    row = next(x for x in lst.json()["items"] if x["id"] == m["id"])
    assert "display_key" not in row
    full = requests.get(f"{base_url}{row['erp_url']}", timeout=30)
    assert full.status_code == 200 and full.content[:3] == b"\xff\xd8\xff", full.status_code
    thumb = requests.get(f"{base_url}{row['erp_url']}&size=thumb", timeout=30)
    assert thumb.status_code == 200 and thumb.content[:4] == b"RIFF"  # WebP thumb made from the HEIC


def test_heic_project_photo_keeps_original_and_serves_jpeg(base_url, admin_headers):
    proj = requests.get(f"{base_url}/api/projects", headers=admin_headers, timeout=30).json()["items"][0]
    data = _heic()
    r = requests.post(
        f"{base_url}/api/projects/{proj['id']}/photos",
        files={"file": ("cover.heic", data, "image/heic")},
        headers=admin_headers,
        timeout=60,
    )
    assert r.status_code in (200, 201), r.text
    ph = DB.projects.find_one({"id": proj["id"]}, {"_id": 0, "photos": 1})["photos"][-1]
    assert ph["mime"] == "image/heic" and ph["display_key"] != ph["storage_key"]
    got = requests.get(f"{base_url}{ph['url']}", timeout=30)
    assert got.status_code == 200 and got.content[:3] == b"\xff\xd8\xff"
    requests.delete(f"{base_url}/api/projects/{proj['id']}/photos/{ph['id']}", headers=admin_headers, timeout=30)


def test_heic_in_the_stage_gallery_is_an_image_with_thumbs(base_url, admin_headers):
    import hashlib

    blk = DB.blocks.find_one({"milestones.0": {"$exists": True}}, {"_id": 0})
    data = _heic()
    meta = {"filename": "stage.heic", "size": len(data), "entity_type": "milestone", "entity_id": f"{blk['id']}:1"}
    meta |= {"kind": "construction_photo", "project_id": blk["project_id"]}
    u = requests.post(f"{base_url}/api/uploads/init", json=meta, headers=admin_headers, timeout=30)
    assert u.status_code in (200, 201), u.text
    u = u.json()
    requests.put(
        f"{base_url}/api/uploads/{u['id']}/parts/1",
        data=data,
        headers={
            **admin_headers,
            "Content-Type": "application/octet-stream",
            "X-Part-Sha256": hashlib.sha256(data).hexdigest(),
        },
        timeout=30,
    ).raise_for_status()
    fid = requests.post(f"{base_url}/api/uploads/{u['id']}/complete", headers=admin_headers, timeout=60).json()["id"]
    assert _wait_variants(fid)["variants_state"] == "ready"
    f = requests.get(f"{base_url}/api/files/{fid}", headers=admin_headers, timeout=30).json()
    assert f["is_image"] is True and {"thumb", "display", "medium", "large"} <= set(f["variants"])
    t = requests.get(f"{base_url}{f['variants']['thumb']}", headers=admin_headers, timeout=30)
    assert t.status_code == 200 and t.content[:3] == b"\xff\xd8\xff"


# ---- no dormancy ---------------------------------------------------------------------------------------------------
BYPASS = os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", "kkt-test-bypass-local")


def _env(**kw):
    base = {"KKT_ROLE": "test", "KKT_SUPABASE_ASSUME_REAL": "1", "BACKUP_ENABLED": "0", "KKT_STORAGE_GUARD": "1"}
    return {**os.environ, **base, "LOGIN_RATE_LIMIT_BYPASS_TOKEN": BYPASS, "DEMO_AUTO_REFRESH": "false", **kw}


def _run_py(code: str, **env) -> dict:
    p = subprocess.run(
        [sys.executable, "-c", code], cwd=HERE, env=_env(**env), capture_output=True, text=True, timeout=600
    )
    assert p.returncode == 0, p.stderr[-2000:]
    return json.loads(p.stdout.strip().splitlines()[-1])


def test_fresh_backend_first_request_is_a_portal_file_open(base_url, admin_headers):
    from tests.test_phase3v_d import _pdf

    ph = _portal(base_url)
    bk = requests.get(f"{base_url}/api/portal/bookings", headers=ph, timeout=30).json()["items"][0]
    body = _pdf()
    up = requests.post(
        f"{base_url}/api/documents",
        files={"file": ("r1.pdf", body, "application/pdf")},
        data={"entity_type": "booking", "entity_id": bk["id"]},
        headers=admin_headers,
        timeout=60,
    )
    assert up.status_code == 201, up.text
    did = up.json()["id"]
    DB.documents.update_one({"id": did}, {"$set": {"shared_with_customer": True}})
    src = {"size": len(body)}
    port = 8013
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "server:app", "--host", "127.0.0.1", "--port", str(port)],
        cwd=HERE,
        env=_env(ERP_PUBLIC_URL=f"http://localhost:{port}", KKT_SELF_BASE=f"http://127.0.0.1:{port}"),
        stdout=open("/tmp/kkt_r1_fresh.log", "w"),
        stderr=subprocess.STDOUT,
    )
    try:
        for _ in range(90):
            try:
                if requests.get(f"http://127.0.0.1:{port}/api/health", timeout=2).status_code == 200:
                    break
            except requests.RequestException:
                pass
            time.sleep(1)
        b = f"http://127.0.0.1:{port}"
        r = requests.post(
            f"{b}/api/portal/auth/login",
            json={"phone": "9431023456", "password": "Buyer@12345"},
            headers={"X-Rate-Limit-Bypass": BYPASS},
            timeout=30,
        )
        assert r.status_code == 200, r.text
        tok = {"Authorization": f"Bearer {r.json()['access_token']}"}
        got = requests.get(f"{b}/api/portal/bookings/{bk['id']}/documents/{did}/download", headers=tok, timeout=60)
        assert got.status_code == 200, (got.status_code, got.text[:300])
        assert got.content == body
    finally:
        proc.kill()
        DB.documents.delete_one({"id": did})


WAKE = """
import asyncio, json, supa
from services import media
async def main():
    return {"routing": await media.ensure_routing(20), "host_ok": supa.host_ok()}
print(json.dumps(asyncio.run(main())))
"""

BACKUP = """
import asyncio, json, supa
from services import backup_py
async def main():
    d = await backup_py.run("r1 no-request test")
    return {"verified": d["verified"], "secondary": d.get("secondary", {}).get("state"), "host_ok": supa.host_ok()}
print(json.dumps(asyncio.run(main())))
"""


def test_fresh_process_with_no_request_backs_up_both_copies(base_url):
    out = _run_py(BACKUP, ERP_PUBLIC_URL=base_url.replace("127.0.0.1", "localhost"))
    assert out == {"verified": True, "secondary": "ok", "host_ok": True}, out


def test_a_fork_never_verifies_and_never_touches_storage(base_url):
    from tools import fake_supabase

    fork_db = f"kkt_test_fork_{secrets.token_hex(3)}"
    before = requests.get(f"{fake_supabase.URL}/stats", timeout=10).json()
    try:
        out = _run_py(WAKE, DB_NAME=fork_db, ERP_PUBLIC_URL=base_url.replace("127.0.0.1", "localhost"))
        assert out == {"routing": False, "host_ok": False}, out
        read = _run_py(
            """
import asyncio, json, supa
async def main():
    try:
        await supa.req("GET", "/storage/v1/bucket")
        return {"read": "served"}
    except supa.Unavailable as e:
        return {"read": "refused"}
print(json.dumps(asyncio.run(main())))
""",
            DB_NAME=fork_db,
            ERP_PUBLIC_URL=base_url.replace("127.0.0.1", "localhost"),
        )
        assert read == {"read": "refused"}
    finally:
        MongoClient(os.environ["MONGO_URL"]).drop_database(fork_db)
    assert requests.get(f"{fake_supabase.URL}/stats", timeout=10).json() == before


def test_host_proof_answers_only_for_its_own_nonce(base_url):
    n = secrets.token_hex(16)
    assert requests.get(f"{base_url}/api/health/host-proof", params={"n": n}, timeout=10).json() == {"ok": False}
    DB.host_proofs.insert_one({"nonce": n})
    try:
        assert requests.get(f"{base_url}/api/health/host-proof", params={"n": n}, timeout=10).json() == {"ok": True}
    finally:
        DB.host_proofs.delete_one({"nonce": n})


_ = io
