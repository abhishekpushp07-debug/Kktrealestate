"""3V-D REQ-728…730 / Q-122: a record save that fails after the file was stored leaves no stored object (20 forced
failures across every server upload path); stored files with no record are listed, never deleted; HEIC keeps the
original and gets a JPEG display version."""

import io
import os
import secrets
import time
import uuid

import pytest
import requests
from pymongo import MongoClient

from tools import fake_storage, fake_supabase

DB = MongoClient(os.environ["MONGO_URL"])[os.environ.get("KKT_TEST_DB", "kkt_test")]
pytestmark = pytest.mark.load_sensitive  # the fault switch is process-wide: nothing else may upload meanwhile


def _objects() -> set[str]:
    out = set()
    for root in (fake_storage.ROOT, fake_supabase.ROOT):
        for d, _s, files in os.walk(root):
            out |= {os.path.join(d, f) for f in files if not f.endswith(".meta") and f != "_buckets.json"}
    return out


def _png() -> bytes:
    from PIL import Image

    im = Image.new("RGB", (40, 30), tuple(secrets.token_bytes(3)))
    buf = io.BytesIO()
    im.save(buf, "PNG", pnginfo=_salt())
    return buf.getvalue()


def _salt():
    from PIL import PngImagePlugin

    info = PngImagePlugin.PngInfo()
    info.add_text("salt", secrets.token_hex(8))  # unique bytes: never a dedupe hit on an existing object
    return info


def _pdf() -> bytes:
    return b"%PDF-1.4\n%" + secrets.token_hex(16).encode() + b"\n%%EOF\n"


def _fault(n: int):
    DB.settings.update_one({"key": "test_fault_record_save"}, {"$set": {"value": n}}, upsert=True)


def _portal(base_url):
    r = requests.post(
        f"{base_url}/api/portal/auth/login", json={"phone": "9431023456", "password": "Buyer@12345"}, timeout=30
    )
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def _paths(base_url, h):
    api = f"{base_url}/api"
    proj = requests.get(f"{api}/projects", headers=h, timeout=30).json()["items"][0]
    blk = DB.blocks.find_one({"project_id": proj["id"], "milestones.status": "Completed"}, {"_id": 0}) or {}
    seq = next((m["seq"] for m in blk.get("milestones") or [] if m["status"] == "Completed"), None)
    ph = _portal(base_url)
    bk = requests.get(f"{api}/portal/bookings", headers=ph, timeout=30).json()["items"][0]

    def documents():
        return requests.post(
            f"{api}/documents",
            files={"file": ("t.pdf", _pdf(), "application/pdf")},
            data={"entity_type": "project", "entity_id": proj["id"]},
            headers=h,
            timeout=60,
        )

    def cms():
        return requests.post(f"{api}/cms/media", files={"file": ("t.png", _png(), "image/png")}, headers=h, timeout=60)

    def project_photo():
        return requests.post(
            f"{api}/projects/{proj['id']}/photos", files={"file": ("t.png", _png(), "image/png")}, headers=h, timeout=60
        )

    def construction():
        return requests.post(
            f"{api}/blocks/{blk['id']}/milestones/{seq}/photos",
            files=[("files", ("t.png", _png(), "image/png"))],
            headers=h,
            timeout=60,
        )

    def resumable():
        data = _pdf()
        import hashlib

        u = requests.post(
            f"{api}/uploads/init",
            json={"filename": "t.pdf", "size": len(data), "entity_type": "project", "entity_id": proj["id"]},
            headers=h,
            timeout=30,
        ).json()
        requests.put(
            f"{api}/uploads/{u['id']}/parts/1",
            data=data,
            headers={
                **h,
                "Content-Type": "application/octet-stream",
                "X-Part-Sha256": hashlib.sha256(data).hexdigest(),
            },
            timeout=30,
        ).raise_for_status()
        return requests.post(f"{api}/uploads/{u['id']}/complete", headers=h, timeout=60)

    def portal_sr():
        return requests.post(
            f"{api}/portal/service-requests",
            data={
                "booking_id": bk["id"],
                "category": "Payment query",
                "subject": "TEST 3V-D",
                "description": "forced failure",
                "priority": "Low",
            },
            files=[("files", ("a.png", _png(), "image/png")), ("files", ("b.pdf", _pdf(), "application/pdf"))],
            headers={**ph, "Idempotency-Key": str(uuid.uuid4())},
            timeout=60,
        )

    def direct():
        import hashlib

        data = _png()
        s = requests.post(
            f"{api}/media/uploads/sign",
            json={
                "filename": "d.png",
                "size": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
                "entity_type": "project",
                "entity_id": proj["id"],
            },
            headers=h,
            timeout=30,
        ).json()
        if s.get("mode") == "signed":
            requests.put(
                s["signed_url"], data=data, headers={"Content-Type": "image/png"}, timeout=30
            ).raise_for_status()
        return requests.post(f"{api}/media/uploads/{s['upload_id']}/confirm", headers=h, timeout=60)

    out = {
        "direct": direct,
        "documents": documents,
        "cms": cms,
        "project_photo": project_photo,
        "resumable": resumable,
        "portal_sr": portal_sr,
    }
    if seq is not None:
        out["construction"] = construction
    return out


COUNTS = ("documents", "cms_media", "construction_photos", "files", "service_requests")


def _records():
    return {c: DB[c].count_documents({}) for c in COUNTS} | {
        "project_photos": sum(len(p.get("photos") or []) for p in DB.projects.find({}, {"photos": 1}))
    }


def test_q122_twenty_forced_record_failures_leave_no_stored_object(base_url, admin_headers):
    paths = _paths(base_url, admin_headers)
    before_obj, before_rec, before_ledger = _objects(), _records(), DB.storage_ledger.count_documents({})
    names = list(paths)
    try:
        for i in range(20):
            name = names[i % len(names)]
            _fault(1)
            r = paths[name]()
            assert r.status_code >= 500, (name, r.status_code, r.text[:200])
    finally:
        _fault(0)
    assert _objects() - before_obj == set()  # Q-122: 0 stored objects left
    assert _records() == before_rec  # no half record
    assert DB.storage_ledger.count_documents({}) == before_ledger
    for name in names:  # the same paths succeed without the fault (and do store an object)
        r = paths[name]()
        assert r.status_code in (200, 201), (name, r.text[:200])


def test_later_attachment_refused_removes_the_earlier_one(base_url):
    ph = _portal(base_url)
    bk = requests.get(f"{base_url}/api/portal/bookings", headers=ph, timeout=30).json()["items"][0]
    before = _objects()
    r = requests.post(
        f"{base_url}/api/portal/service-requests",
        data={
            "booking_id": bk["id"],
            "category": "Payment query",
            "subject": "x",
            "description": "y",
            "priority": "Low",
        },
        files=[("files", ("a.png", _png(), "image/png")), ("files", ("b.txt", b"plain text", "text/plain"))],
        headers={**ph, "Idempotency-Key": str(uuid.uuid4())},
        timeout=60,
    )
    assert r.status_code == 422, r.text
    assert _objects() - before == set()


def test_discard_removes_an_unsaved_emergent_object(monkeypatch):
    import asyncio

    import storage
    import supa
    from services import media

    monkeypatch.setattr(supa, "routing_on", lambda: False)
    path = f"kkt-erp/documents/unsaved-{secrets.token_hex(6)}.pdf"

    async def go():
        res = await storage.put_object(path, _pdf(), "application/pdf")
        assert os.path.isfile(fake_storage._file(res["path"]))
        with pytest.raises(RuntimeError):
            async with storage.kept_if_saved(res):
                raise RuntimeError("record save failed")
        return res

    async def nobody(k, **_kw):
        return False

    monkeypatch.setattr(media, "in_use", nobody)
    res = asyncio.run(go())
    assert not os.path.isfile(fake_storage._file(res["path"]))


def test_discard_keeps_an_object_another_record_points_at():
    import asyncio

    import storage
    from services import media

    async def go():
        calls = []

        async def fake_in_use(k, **_kw):
            return True

        orig_in, orig_del = media.in_use, storage.delete_object
        media.in_use = fake_in_use
        storage.delete_object = lambda k: calls.append(k)
        try:
            await storage.discard({"path": "sb:kkt-media/preview/x/y.png"})
            await storage.discard({"path": "kkt-erp/cms/z.png", "deduped": True})
        finally:
            media.in_use, storage.delete_object = orig_in, orig_del
        return calls

    assert asyncio.run(go()) == []


def test_files_without_record_listed_never_deleted(monkeypatch):
    import asyncio

    from motor.motor_asyncio import AsyncIOMotorClient

    from services import media

    path = f"kkt-erp/documents/stray-{secrets.token_hex(6)}.pdf"
    DB.storage_ledger.insert_one({"path": path, "bytes": 9, "purpose": "document", "real": False, "store": "test"})
    try:

        async def go():
            monkeypatch.setattr(media, "db", AsyncIOMotorClient(os.environ["MONGO_URL"])[DB.name])
            return await media.files_without_record()

        stray = asyncio.run(go())
        assert path in {s["object"] for s in stray}
        assert DB.storage_ledger.find_one({"path": path})  # read-only: nothing removed
        keyed = {s["object"] for s in stray}
        for d in DB.documents.find({"storage_key": {"$type": "string"}}, {"storage_key": 1}).limit(50):
            assert d["storage_key"] not in keyed
        assert not any("_healthcheck" in k or "backups/" in k for k in keyed)
    finally:
        DB.storage_ledger.delete_one({"path": path})


def _heic() -> bytes:
    import pillow_heif
    from PIL import Image

    im = Image.new("RGB", (64, 48), tuple(secrets.token_bytes(3)))
    buf = io.BytesIO()
    pillow_heif.from_pillow(im).save(buf, quality=60)
    return buf.getvalue()


def test_heic_keeps_original_and_gets_a_jpeg_display_version(base_url, admin_headers):
    import hashlib

    h, api = admin_headers, f"{base_url}/api"
    proj = requests.get(f"{api}/projects", headers=h, timeout=30).json()["items"][0]
    data = _heic()
    u = requests.post(
        f"{api}/uploads/init",
        json={"filename": "site.heic", "size": len(data), "entity_type": "project", "entity_id": proj["id"]},
        headers=h,
        timeout=30,
    ).json()
    requests.put(
        f"{api}/uploads/{u['id']}/parts/1",
        data=data,
        headers={**h, "Content-Type": "application/octet-stream", "X-Part-Sha256": hashlib.sha256(data).hexdigest()},
        timeout=30,
    ).raise_for_status()
    r = requests.post(f"{api}/uploads/{u['id']}/complete", headers=h, timeout=60)
    assert r.status_code == 201, r.text
    fid = r.json()["id"]
    for _ in range(60):
        f = DB.files.find_one({"id": fid}, {"_id": 0})
        if f.get("variants_state") in ("ready", "failed", "original_only"):
            break
        time.sleep(0.5)
    assert f["content_type"] == "image/heic" and f["variants_state"] == "ready", f
    assert f["sha256"] == hashlib.sha256(data).hexdigest()  # the original is kept as uploaded
    meta = requests.get(f"{api}/files/{fid}", headers=h, timeout=30).json()
    disp = meta["variants"]["display"]
    got = requests.get(f"{base_url}{disp}", headers=h, timeout=30, allow_redirects=True)
    assert got.status_code == 200 and got.content[:3] == b"\xff\xd8\xff", got.status_code  # a JPEG


def test_heic_without_the_library_is_original_only(monkeypatch):
    from services import heic

    monkeypatch.setitem(heic._state, "ok", None)
    import builtins

    real = builtins.__import__

    def no_heif(name, *a, **k):
        if name.startswith("pillow_heif"):
            raise ImportError("missing")
        return real(name, *a, **k)

    monkeypatch.setattr(builtins, "__import__", no_heif)
    assert heic.ready() is False
    monkeypatch.setitem(heic._state, "ok", None)
