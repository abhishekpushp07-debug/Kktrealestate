"""Phase 3SB: Supabase media pipeline against the local fake Supabase (REQ-516…525, JRN-295…302)."""

import asyncio
import base64
import hashlib
import io
import os
import sys
import time
import uuid

import httpx
import pytest
import requests
from pymongo import MongoClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import supa  # noqa: E402
from tests.conftest import BASE, TEST_DB  # noqa: E402

DB = MongoClient(os.environ["MONGO_URL"])[TEST_DB]
FAKE = os.environ["KKT_SUPABASE_URL"]


def _hdr(email):
    r = requests.post(
        f"{BASE}/api/auth/login", json={"email": email, "password": os.environ["TEST_PASSWORD"]}, timeout=30
    )
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture(scope="module")
def A():
    return _hdr("admin@kkt.in")


def _png(w=64, h=48, seed=0):
    from PIL import Image

    buf = io.BytesIO()
    Image.effect_noise((w, h), 40 + seed).convert("RGB").save(buf, "PNG")
    return buf.getvalue()


def _pdf(n=200, salt=""):
    return b"%PDF-1.4\n" + (salt or uuid.uuid4().hex).encode() + b"x" * n


def _sign(h, name, data, **meta):
    body = {"filename": name, "size": len(data), "sha256": hashlib.sha256(data).hexdigest(), **meta}
    return requests.post(f"{BASE}/api/media/uploads/sign", json=body, headers=h, timeout=30)


def _tus(s, data, drop_after=None):
    b64 = lambda v: base64.b64encode(v.encode()).decode()  # noqa: E731
    md = f"bucketName {b64(s['bucket'])},objectName {b64(s['object_name'])},contentType {b64(s['content_type'])}"
    th = {"Tus-Resumable": "1.0.0"}
    r = httpx.post(
        s["tus_endpoint"],
        headers={**th, "x-signature": s["token"], "Upload-Length": str(len(data)), "Upload-Metadata": md},
    )
    assert r.status_code == 201, r.text
    loc, off, cs = r.headers["location"], 0, s["chunk_size"]
    while off < len(data):
        if drop_after is not None and off >= drop_after:  # the network drops: ask the server where we are, resume
            off = int(httpx.head(loc, headers=th).headers["upload-offset"])
            drop_after = None
        r = httpx.patch(
            loc,
            content=data[off : off + cs],
            headers={**th, "Upload-Offset": str(off), "Content-Type": "application/offset+octet-stream"},
        )
        assert r.status_code == 204, r.text
        off = int(r.headers["upload-offset"])


def _upload(h, name, data, **meta):
    r = _sign(h, name, data, **meta)
    assert r.status_code == 201, r.text
    s = r.json()
    if s["mode"] == "signed":
        assert httpx.put(s["signed_url"], content=data, headers={"Content-Type": s["content_type"]}).status_code == 200
    elif s["mode"] == "tus":
        _tus(s, data)
    c = requests.post(f"{BASE}/api/media/uploads/{s['upload_id']}/confirm", headers=h, timeout=30)
    return s, c


def _wait(fid, field, want, t=20):
    end = time.time() + t
    while time.time() < end:
        f = DB.files.find_one({"id": fid})
        if f and f.get(field) == want:
            return f
        time.sleep(0.2)
    raise AssertionError(f"{fid} {field} != {want}: {DB.files.find_one({'id': fid}, {'_id': 0, field: 1})}")


def _stats():
    return httpx.get(f"{FAKE}/stats").json()


def test_suite_runs_on_fake_supabase_and_guard_refuses_real(monkeypatch):
    assert supa.active() and not supa.is_real() and os.environ["KKT_STORAGE_GUARD"] == "1"
    monkeypatch.setenv("KKT_SUPABASE_URL", "https://abcd.supabase.co")
    monkeypatch.delenv("KKT_SUPABASE_SMOKE", raising=False)
    with pytest.raises(RuntimeError, match="REAL_SUPABASE_FORBIDDEN"):
        supa._guard(10)
    monkeypatch.setenv("KKT_SUPABASE_SMOKE", "1")
    supa._guard(1024)
    with pytest.raises(RuntimeError, match="REAL_SUPABASE_FORBIDDEN"):
        supa._guard(1025)
    assert supa.tus_endpoint() == "https://abcd.storage.supabase.co/storage/v1/upload/resumable/sign"


def test_media_folder_from_public_url(monkeypatch):
    for url, want in (
        ("https://hindu-oa2-preview--14w2803g.preview.emergentagent.com", "preview"),
        ("http://localhost:3000", "preview"),
        ("", None),
        ("not a url", None),
        ("https://erp.kkt.in", "prod"),
        ("https://kkt-erp.emergent.host", "prod"),
    ):
        monkeypatch.setenv("ERP_PUBLIC_URL", url)
        assert supa.env_name() == want, url
    monkeypatch.setenv("MEDIA_ENV", "preview")  # never read: the live slot may carry a copied value
    monkeypatch.setenv("ERP_PUBLIC_URL", "https://erp.kkt.in")
    assert supa.env_name() == "prod"


def test_shared_project_keys_split_preview_and_prod_folders(monkeypatch):
    """Preview and live share one Supabase project: every object path starts with the deployment's own folder."""
    monkeypatch.setenv("ERP_PUBLIC_URL", "https://hindu-oa2-preview--14w2803g.preview.emergentagent.com")
    assert supa.object_path("c1", "photo", "ab" * 32, "jpg").startswith("preview/c1/photo/")
    monkeypatch.setenv("ERP_PUBLIC_URL", "https://erp.kkt.in")
    assert supa.object_path("c1", "photo", "ab" * 32, "jpg").startswith("prod/c1/photo/")


def test_real_missing_object_answers_are_not_found():
    """Real Supabase: a missing object is 400/422 + NoSuchKey (GET) or a body-less 400 (HEAD) — never a rejection."""
    import httpx

    def resp(method, code, body=b""):
        return httpx.Response(
            code, content=body, request=httpx.Request(method, "https://x.supabase.co/storage/v1/object/a")
        )

    nf = b'{"statusCode":"404","error":"not_found","message":"Object not found","code":"NoSuchKey"}'
    assert supa._check(resp("HEAD", 400), ok404=True) is None
    assert supa._check(resp("HEAD", 422), ok404=True) is None
    assert supa._check(resp("GET", 400, nf), ok404=True) is None
    with pytest.raises(supa.Rejected):
        supa._check(resp("POST", 400, b'{"statusCode":"415","error":"invalid_mime_type"}'), ok404=True)


def test_routing_by_kind(monkeypatch):
    monkeypatch.setitem(supa._ready, "buckets", True)
    assert supa.bucket_for("kyc_pan", "image/png") == "kkt-kyc"
    assert supa.bucket_for("site_photo", "image/jpeg") == "kkt-media"
    assert supa.bucket_for("agreement", "application/pdf") == "kkt-docs"
    import storage

    assert storage.provider_for("kkt-erp/backups/x.gz") == "emergent"
    assert storage.provider_for("brochures/p.pdf") == "emergent"
    assert storage.provider_for("kkt-erp/cms/a.png") == "supabase"


def test_buckets_private_with_limits(A):
    r = requests.post(f"{BASE}/api/media/buckets", headers=A, timeout=30)
    assert r.status_code == 200, r.text
    b = {x["id"]: x for x in r.json()["buckets"]}
    assert set(b) == {"kkt-media", "kkt-docs", "kkt-kyc"} and not any(x["public"] for x in b.values())
    assert b["kkt-kyc"]["file_size_limit"] == 10 * 1024 * 1024 and b["kkt-docs"]["file_size_limit"] == 50 * 1024 * 1024


def test_direct_pdf_upload_ledger_and_signed_open(A):
    data = _pdf()
    s, c = _upload(A, "agreement.pdf", data, kind="agreement", entity_type="project", entity_id="p-3sb")
    assert s["mode"] == "signed" and s["bucket"] == "kkt-docs" and "service" not in str(s).lower()
    assert s["object_name"].startswith("preview/") and s["object_name"].endswith(
        hashlib.sha256(data).hexdigest() + ".pdf"
    )
    assert c.status_code == 201, c.text
    f = c.json()
    assert f["provider"] == "supabase" and "storage_key" not in f
    led = DB.storage_ledger.find_one({"provider": "supabase", "path": s["object_name"]})
    assert (
        led
        and led["bucket"] == "kkt-docs"
        and led["bytes"] == len(data)
        and led["sha256"] == hashlib.sha256(data).hexdigest()
    )
    assert led["real"] is False
    _wait(f["id"], "hash_state", "verified")
    r = requests.get(f"{BASE}{f['url']}", allow_redirects=False, timeout=30)
    assert r.status_code == 307 and "token=" in r.headers["location"]
    assert httpx.get(r.headers["location"]).content == data


def test_picture_variants_thumb_and_display(A):
    data = _png(2000, 1200, 1)
    s, c = _upload(A, "site.png", data, kind="site_photo", entity_type="project", entity_id="p-3sb")
    assert s["bucket"] == "kkt-media" and c.status_code == 201, c.text
    f = _wait(c.json()["id"], "variants_state", "ready")
    assert set(f["variant_names"]) == {"thumb", "display"}
    lst = requests.get(
        f"{BASE}/api/files", params={"entity_id": "p-3sb", "kind": "site_photo"}, headers=A, timeout=30
    ).json()["items"]
    v = next(x for x in lst if x["id"] == f["id"])["variants"]
    from PIL import Image

    for name, px in (("thumb", 320), ("medium", 1600)):
        r = requests.get(f"{BASE}{v[name]}", allow_redirects=False, timeout=30)
        assert r.status_code == 307
        im = Image.open(io.BytesIO(httpx.get(r.headers["location"]).content))
        assert im.format == "WEBP" and max(im.size) == px
    bad = v["thumb"].replace("sig=", "sig=0")
    assert requests.get(f"{BASE}{bad}", allow_redirects=False, timeout=30).status_code == 403


def test_same_content_stored_once(A):
    data = _pdf(salt="same-3sb-" + uuid.uuid4().hex)
    _, c1 = _upload(A, "a.pdf", data, kind="agreement", entity_type="customer", entity_id="c1-3sb")
    s2, c2 = _upload(A, "b.pdf", data, kind="agreement", entity_type="customer", entity_id="c2-3sb")
    assert c1.status_code == 201 and c2.status_code == 201 and s2["mode"] == "done"
    assert DB.storage_ledger.count_documents({"provider": "supabase", "sha256": hashlib.sha256(data).hexdigest()}) == 1
    k = {DB.files.find_one({"id": c["id"]})["storage_key"] for c in (c1.json(), c2.json())}
    assert len(k) == 1


def test_wrong_type_refused_and_removed(A):
    exe = b"MZ\x90\x00" + os.urandom(300)
    s = _sign(A, "invoice.pdf", exe, kind="agreement").json()
    assert httpx.put(s["signed_url"], content=exe, headers={"Content-Type": "application/pdf"}).status_code == 200
    c = requests.post(f"{BASE}/api/media/uploads/{s['upload_id']}/confirm", headers=A, timeout=30)
    assert c.status_code == 415 and c.json()["code"] == "FILE_SIGNATURE_MISMATCH"
    assert asyncio.run(supa.head(s["bucket"], s["object_name"])) is None


def test_too_big_and_unconfirmed(A):
    r = requests.post(
        f"{BASE}/api/media/uploads/sign",
        json={"filename": "huge.pdf", "size": 51 * 1024 * 1024, "sha256": "a" * 64, "kind": "agreement"},
        headers=A,
        timeout=30,
    )
    assert r.status_code == 413 and "50 MB" in r.json()["detail"]
    lim = requests.get(f"{BASE}/api/media/limits", headers=A, timeout=30).json()
    assert lim["provider"] == "supabase" and lim["max_bytes"] == 50 * 1024 * 1024
    s = _sign(A, "never.pdf", _pdf(), kind="agreement").json()
    c = requests.post(f"{BASE}/api/media/uploads/{s['upload_id']}/confirm", headers=A, timeout=30)
    assert c.status_code == 409 and c.json()["code"] == "UPLOAD_INCOMPLETE"


def test_orphans_cleaned(A):
    data = _pdf()
    s = _sign(A, "orphan.pdf", data, kind="agreement").json()
    httpx.put(s["signed_url"], content=data, headers={"Content-Type": "application/pdf"})
    DB.media_uploads.update_one({"id": s["upload_id"]}, {"$set": {"created_at": "2020-01-01T00:00:00+00:00"}})
    r = requests.post(f"{BASE}/api/media/cleanup", headers=A, timeout=60)
    assert r.status_code == 200 and r.json()["removed"] >= 1
    assert asyncio.run(supa.head(s["bucket"], s["object_name"])) is None
    assert DB.media_uploads.find_one({"id": s["upload_id"]})["state"] == "expired"


def test_big_pdf_resumable_with_drop(A):
    data = b"%PDF-1.7\n" + os.urandom(13 * 1024 * 1024)
    s = _sign(A, "big-agreement.pdf", data, kind="agreement").json()
    assert s["mode"] == "tus" and s["chunk_size"] == 6 * 1024 * 1024
    _tus(s, data, drop_after=6 * 1024 * 1024)
    c = requests.post(f"{BASE}/api/media/uploads/{s['upload_id']}/confirm", headers=A, timeout=60)
    assert c.status_code == 201, c.text
    _wait(c.json()["id"], "hash_state", "verified", 60)


def test_kyc_private_60s_and_permission(A):
    png = _png(40, 40, 7)
    meta = {"kind": "kyc_pan", "entity_type": "co_applicant", "entity_id": "co-3sb-" + uuid.uuid4().hex[:6]}
    s, c = _upload(A, "pan.png", png, **meta)
    assert s["bucket"] == "kkt-kyc" and c.status_code == 201, c.text
    fid = c.json()["id"]
    u = requests.get(f"{BASE}/api/files/{fid}/url", headers=A, timeout=30).json()
    assert u["expires_in_s"] == 60
    assert DB.audit_logs.find_one({"action": "kyc.file_reveal", "entity_id": fid}) is not None
    S = _hdr("sales@kkt.in")
    assert requests.get(f"{BASE}/api/files/{fid}/url", headers=S, timeout=30).status_code == 403
    r = requests.get(f"{BASE}{u['url']}", allow_redirects=False, timeout=30)
    assert r.status_code == 307
    f = _wait(fid, "variants_state", "ready")
    assert all(v.startswith("sb:kkt-kyc/") for v in f["variant_names"].values())  # KYC variants never leave kkt-kyc


def test_view_links_expire():
    k = asyncio.run(
        supa.put("kkt-docs", f"preview/t/document/2026/11/{uuid.uuid4().hex}.pdf", _pdf(), "application/pdf")
    )
    u = asyncio.run(supa.sign_view(*supa.split(k), 1))
    time.sleep(1.3)
    assert httpx.get(u).status_code >= 400
    b, p = supa.split(k)
    assert httpx.get(f"{FAKE}/storage/v1/object/public/{b}/{p}").status_code >= 400  # private: no public path


def test_supabase_down_is_fast_and_clear(monkeypatch):
    monkeypatch.setenv("KKT_SUPABASE_URL", "http://127.0.0.1:9")
    supa._clients.clear()
    t0 = time.perf_counter()
    with pytest.raises(supa.Unavailable) as e:
        asyncio.run(supa.put("kkt-docs", "preview/x/document/2026/11/a.pdf", b"%PDF-", "application/pdf"))
    assert (
        time.perf_counter() - t0 < 5
        and e.value.status_code == 503
        and e.value.detail == "Storage unavailable — try again"
    )


def test_migration_copies_verifies_and_switches(A, migration_lock):
    import storage

    key = f"construction/p-3sb/b/1/{uuid.uuid4().hex}-old.jpg"
    from PIL import Image

    buf = io.BytesIO()
    Image.new("RGB", (80, 60), (10, 90, 40)).save(buf, "JPEG")
    data = buf.getvalue()
    storage._put(key, data, "image/jpeg")  # an Emergent copy (fake Emergent server)
    pid = str(uuid.uuid4())
    co = DB.companies.find_one({}, {"id": 1})["id"]
    blk = DB.blocks.find_one({"construction_stages.0": {"$exists": True}}, {"id": 1, "project_id": 1}) or {}
    DB.construction_photos.insert_one(
        {
            "id": pid,
            "company_id": co,
            "project_id": blk.get("project_id"),
            "block_id": blk.get("id"),
            "milestone_seq": 1,
            "storage_key": key,
            "mime": "image/jpeg",
            "created_at": "2026-05-04T10:00:00+00:00",
            "is_active": True,
        }
    )
    for _ in range(2):  # the start-up switch-on may still be migrating: wait for it, then run once more
        r = requests.post(f"{BASE}/api/media/migrate", headers=A, timeout=30)
        assert r.status_code in (202, 409), r.text
        end = time.time() + 120
        while time.time() < end:
            rep = requests.get(f"{BASE}/api/media/migrate", headers=A, timeout=30).json()
            if rep.get("state") == "done" and r.status_code == 202:
                break
            if rep.get("state") == "done":
                break
            time.sleep(0.5)
        if DB.construction_photos.find_one({"id": pid})["storage_key"].startswith("sb:"):
            break
    assert rep["state"] == "done"
    d = DB.construction_photos.find_one({"id": pid})
    assert (
        d["storage_key"].startswith("sb:kkt-media/preview/")
        and "/2026/05/" in d["storage_key"]
        and d["legacy_storage_key"] == key
    )
    assert asyncio.run(supa.get(*supa.split(d["storage_key"])))[0] == data
    again = requests.post(f"{BASE}/api/media/migrate", headers=A, timeout=30)  # idempotent: nothing new to copy
    assert again.status_code in (202, 409)
    integ = requests.post(f"{BASE}/api/media/integrity", headers=A, timeout=120).json()
    assert integ["checked"] >= 1
    assert not [m for m in integ["missing"] if m["id"] == pid]
    DB.construction_photos.delete_one({"id": pid})


def test_system_health_line(A):
    s = requests.get(f"{BASE}/api/admin/ops", headers=A, timeout=60).json()["supabase_storage"]
    assert (
        s["configured"]
        and s["connected"]
        and s["plan_bytes"]
        == int(float(os.environ.get("SUPABASE_PLAN_GB") or 1) * 1024**3)  # plan from env (Pro = 100)
        and s["media_folder"] == "preview"
        and s["tone"] in ("ok", "amber", "red")
    )
    assert {b["bucket"] for b in s["by_bucket"]} >= {"kkt-docs", "kkt-media"}


def test_switch_on_verifies_buckets_then_migrates(A, migration_lock):
    """The start-up path by hand: buckets verified → routing on → migration running or already finished clean."""
    r = requests.post(f"{BASE}/api/media/switch-on", headers=A, timeout=60)
    assert r.status_code == 200 and r.json()["switched_on"] is True, r.text
    assert all(not b["public"] for b in r.json()["buckets"])
    s = requests.get(f"{BASE}/api/admin/ops", headers=A, timeout=60).json()["supabase_storage"]
    assert s["routing"] is True and s["migration"]["state"] in ("running", "done")


def test_dormant_without_keys(monkeypatch):
    """No keys → uploads stay on Emergent exactly as before; System Health says how to switch on."""
    import storage

    for k in ("KKT_SUPABASE_URL", "KKT_SUPABASE_KEY", "SUPABASE_URL", "SUPABASE_SERVICE_ROLE_KEY"):
        monkeypatch.delenv(k, raising=False)
    assert not supa.active() and not supa.routing_on()
    assert storage.provider_for("kkt-erp/cms/a.png") == "emergent"
    assert storage.provider_for("files/ab/x.pdf") == "emergent"


def test_real_project_waits_for_smoke(monkeypatch):
    """A real project: no buckets / routing / migration until the ≤ 1 KB real smoke passed for this very URL."""
    import asyncio

    from services import media

    class _S:
        def __init__(self, v):
            self.v = v

        async def find_one(self, *a, **k):
            return self.v

    class _D:
        settings = None

    monkeypatch.setenv("KKT_SUPABASE_URL", "https://abcdefgh.supabase.co")
    monkeypatch.setenv("KKT_SUPABASE_KEY", "x")
    d = _D()
    monkeypatch.setattr(media, "db", d)
    monkeypatch.setitem(supa._ready, "buckets", False)  # earlier in-process fake-Supabase tests may leave it True
    for value, gated in (
        (None, True),
        ({"value": {"ok": False, "host": "abcdefgh.supabase.co"}}, True),
        ({"value": {"ok": True, "host": "other.supabase.co"}}, True),
        ({"value": {"ok": True, "host": "abcdefgh.supabase.co"}}, False),
    ):
        d.settings = _S(value)
        assert (asyncio.run(media.smoke_gate()) is not None) is gated, value
    d.settings = _S(None)
    out = asyncio.run(media.switch_on())
    assert out["switched_on"] is False and "smoke" in out["why"] and not supa.routing_on()


def test_plan_bands_follow_the_configured_plan(monkeypatch):
    """SUPABASE_PLAN_GB = 100 (Pro): amber at 70 GB, red at 90 GB; the plan size only colours the line."""
    from services import media

    monkeypatch.setenv("SUPABASE_PLAN_GB", "100")
    plan, gb = supa.plan_bytes(), 1024**3
    assert plan == 100 * gb
    assert [media.tone(x * gb, plan) for x in (8, 69, 70, 89, 90)] == ["ok", "ok", "amber", "amber", "red"]


def test_ledger_counts_each_stored_object_once():
    """Content-hash paths are put again on dedupe / migration retries: the usage ledger keeps one row per object."""
    import asyncio

    from motor.motor_asyncio import AsyncIOMotorClient

    from tools.supa_real_smoke import PNG

    path = f"preview/t/photo/{uuid.uuid4().hex}.png"

    async def put3():
        mdb = AsyncIOMotorClient(os.environ["MONGO_URL"])[TEST_DB]
        for _ in range(3):
            await supa.ledger(mdb, "kkt-media", path, len(PNG), "image/png", "x")

    asyncio.run(put3())
    assert DB.storage_ledger.count_documents({"bucket": "kkt-media", "path": path}) == 1
    DB.storage_ledger.delete_many({"path": path})
