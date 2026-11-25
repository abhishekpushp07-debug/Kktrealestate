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


# ---- 3V-D r2: the self-check can fail (no hairpin egress / DNS / proxy) — a request on the host still verifies -----
NOHOST = "kkt-r2-nohost.preview.emergentagent.com"  # resolves nowhere useful: the self-check can never succeed


def _fresh(port: int, log: str):
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "server:app", "--host", "127.0.0.1", "--port", str(port)],
        cwd=HERE,
        env=_env(ERP_PUBLIC_URL=f"https://{NOHOST}", KKT_SELF_BASE=f"http://127.0.0.1:{port}"),
        stdout=open(log, "w"),
        stderr=subprocess.STDOUT,
    )
    for _ in range(90):
        try:
            if requests.get(f"http://127.0.0.1:{port}/api/health", timeout=2).status_code == 200:
                return proc
        except requests.RequestException:
            pass
        time.sleep(1)
    proc.kill()
    raise RuntimeError(f"fresh backend did not start: {log}")


def _shared_doc(base_url, admin_headers, bk):
    from tests.test_phase3v_d import _pdf

    body = _pdf()
    up = requests.post(
        f"{base_url}/api/documents",
        files={"file": ("r2.pdf", body, "application/pdf")},
        data={"entity_type": "booking", "entity_id": bk["id"]},
        headers=admin_headers,
        timeout=60,
    )
    assert up.status_code == 201, up.text
    DB.documents.update_one({"id": up.json()["id"]}, {"$set": {"shared_with_customer": True}})
    return up.json()["id"], body


def _login(b, path, body):
    r = requests.post(f"{b}{path}", json=body, headers={"X-Rate-Limit-Bypass": BYPASS}, timeout=30)
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_self_check_unreachable_then_portal_request_on_host_serves_the_file(base_url, admin_headers):
    ph = _portal(base_url)
    bk = requests.get(f"{base_url}/api/portal/bookings", headers=ph, timeout=30).json()["items"][0]
    did, body = _shared_doc(base_url, admin_headers, bk)
    port = 8014
    proc = _fresh(port, "/tmp/kkt_r2_portal.log")
    b = f"http://127.0.0.1:{port}"
    try:
        tok = _login(b, "/api/portal/auth/login", {"phone": "9431023456", "password": "Buyer@12345"})
        got = requests.get(
            f"{b}/api/portal/bookings/{bk['id']}/documents/{did}/download",
            headers={**tok, "X-Forwarded-Host": NOHOST},
            timeout=60,
        )
        assert got.status_code == 200 and got.content == body, (got.status_code, got.text[:300])
        staff = _login(b, "/api/auth/login", {"email": "admin@kkt.in", "password": os.environ["TEST_PASSWORD"]})
        for _ in range(20):  # reads need only the host proof; the bucket check (for uploads) follows within seconds
            via = requests.get(f"{b}/api/admin/ops", headers=staff, timeout=60).json()["supabase_storage"]
            if (via := via["routing_via"])["on"]:
                break
            time.sleep(1)
        assert via["on"] is True and via["via"] == "portal request on host", via
    finally:
        proc.kill()
        DB.documents.delete_one({"id": did})


def test_self_check_unreachable_then_staff_request_on_host_serves_the_file(base_url, admin_headers):
    ph = _portal(base_url)
    bk = requests.get(f"{base_url}/api/portal/bookings", headers=ph, timeout=30).json()["items"][0]
    did, body = _shared_doc(base_url, admin_headers, bk)
    port = 8015
    proc = _fresh(port, "/tmp/kkt_r2_staff.log")
    b = f"http://127.0.0.1:{port}"
    try:
        staff = _login(b, "/api/auth/login", {"email": "admin@kkt.in", "password": os.environ["TEST_PASSWORD"]})
        off = requests.get(f"{b}/api/admin/ops", headers=staff, timeout=60).json()["supabase_storage"]["routing_via"]
        assert off["on"] is False and "self-check" in off["reason"], off  # internal host: not a proof
        got = requests.get(
            f"{b}/api/documents/{did}/download", headers={**staff, "X-Forwarded-Host": NOHOST}, timeout=60
        )
        assert got.status_code == 200 and got.content == body, (got.status_code, got.text[:300])
        via = requests.get(f"{b}/api/admin/ops", headers=staff, timeout=60).json()["supabase_storage"]["routing_via"]
        assert via["via"] == "staff request on host", via
    finally:
        proc.kill()
        DB.documents.delete_one({"id": did})


def test_self_check_unreachable_then_signed_link_on_host_serves_the_file(base_url, admin_headers):
    """r2: a copy that can't reach its own URL and has had no session yet — the first request is a signed file link."""
    import hashlib

    from tests.test_phase3v_d import _pdf

    proj = requests.get(f"{base_url}/api/projects", headers=admin_headers, timeout=30).json()["items"][0]
    body = _pdf()
    u = requests.post(
        f"{base_url}/api/uploads/init",
        json={"filename": "link.pdf", "size": len(body), "entity_type": "project", "entity_id": proj["id"]},
        headers=admin_headers,
        timeout=30,
    ).json()
    requests.put(
        f"{base_url}/api/uploads/{u['id']}/parts/1",
        data=body,
        headers={
            **admin_headers,
            "Content-Type": "application/octet-stream",
            "X-Part-Sha256": hashlib.sha256(body).hexdigest(),
        },
        timeout=30,
    ).raise_for_status()
    fid = requests.post(f"{base_url}/api/uploads/{u['id']}/complete", headers=admin_headers, timeout=60).json()["id"]
    link = requests.get(f"{base_url}/api/files/{fid}/url", headers=admin_headers, timeout=30).json()["url"]
    port = 8016
    proc = _fresh(port, "/tmp/kkt_r2_link.log")
    try:
        got = requests.get(f"http://127.0.0.1:{port}{link}", headers={"X-Forwarded-Host": NOHOST}, timeout=60)
        if got.status_code in (302, 307):
            got = requests.get(got.headers["location"], timeout=60)
        assert got.status_code == 200 and got.content == body, (got.status_code, got.text[:300])
        assert "site verified (signed link on host)" in open("/tmp/kkt_r2_link.log").read()
    finally:
        proc.kill()
