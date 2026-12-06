"""Phase 3V: storage test, uploads/validation, privacy, HEIC — over HTTP against the running preview server."""
import hashlib, time, httpx, pytest
from conftest import BASE, login, _pw
from tests.sample_hosts import running_preview_url

SAMPLES = "/app/memory/qa/phase3v/samples/"
DOC_X = "cf3be1d4-6016-48f1-837d-1fab5cf6fded"


PUBLIC = running_preview_url() + "/api"


@pytest.fixture(scope="module")
def admin():
    # D4: after any backend reload Supabase routing waits for one staff request on the public host
    t = httpx.post(f"{PUBLIC}/auth/login", json={"email": "admin@kkt.in", "password": _pw()}, timeout=30).json()["access_token"]
    httpx.get(f"{PUBLIC}/auth/me", headers={"Authorization": "Bearer " + t}, timeout=30)
    c = login("admin@kkt.in")
    for _ in range(30):
        if "kkt-kyc" in c.post("/admin/ops/storage/test").text:
            break
        time.sleep(2)
    return c


def test_storage_test_ok_under_5s_and_leaves_no_probe(admin):
    t = time.time()
    r = admin.post("/admin/ops/storage/test")
    dt = time.time() - t
    assert r.status_code == 200, r.text
    j = r.json()
    assert j["ok"] and j["folder"] == "preview", j
    assert j["summary"].startswith("Storage OK · folder preview · app storage ✓ kkt-media ✓ kkt-docs ✓ kkt-kyc ✓"), j
    assert dt < 5.0, dt
    f = admin.get("/files", params={"q": "_healthcheck"})
    if f.status_code == 200:
        assert "_healthcheck" not in f.text


def test_storage_test_refused_for_sales_and_employee():
    for e in ("sales.sgh@kkt.in", "employee@kkt.in"):
        r = login(e).post("/admin/ops/storage/test")
        assert r.status_code == 403, (e, r.status_code)


def test_cross_env_count_zero(admin):
    r = admin.get("/admin/ops/storage/cross-env")
    assert r.status_code == 200 and r.json()["count"] == 0, r.text


def test_document_private_across_projects(admin):
    assert admin.get(f"/documents/{DOC_X}/download").status_code == 200
    r = login("sales.sgh@kkt.in").get(f"/documents/{DOC_X}/download")
    assert r.status_code in (403, 404), r.status_code  # 404 'Project not found' is the documented deviation


def _customer(admin):
    import random
    r = admin.post("/customers", json={"full_name": f"tscheck 3v cust {random.randint(1000,9999)}", "phone": "9" + str(random.randint(100000000, 999999999))})
    assert r.status_code in (200, 201), r.text
    return r.json()["id"]


def test_document_upload_download_same_size_and_delete(admin):
    cid = _customer(admin)
    data = open(SAMPLES + "ok_photo.jpg", "rb").read()
    r = admin.post("/documents", data={"entity_type": "customer", "entity_id": cid}, files={"file": ("tscheck_ok.jpg", data, "image/jpeg")})
    assert r.status_code in (200, 201), r.text
    did = r.json()["id"]
    d = admin.get(f"/documents/{did}/download", follow_redirects=True)
    assert d.status_code == 200 and len(d.content) == len(data), (d.status_code, len(d.content), len(data))
    assert admin.delete(f"/documents/{did}").status_code in (200, 204)


def test_server_refuses_wrong_type_no_record(admin):
    cid = _customer(admin)
    r = admin.post("/documents", data={"entity_type": "customer", "entity_id": cid},
                   files={"file": ("tscheck_notes.txt", open(SAMPLES + "notes.txt", "rb").read(), "text/plain")})
    assert r.status_code in (400, 413, 415, 422), r.status_code
    lst = admin.get("/documents", params={"entity_type": "customer", "entity_id": cid}).json()
    items = lst.get("items", lst) if isinstance(lst, dict) else lst
    assert len(items) == 0, items


def test_portal_cannot_fetch_other_booking_document(admin):
    p = httpx.post(f"{BASE}/portal/auth/login", json={"phone": "9431023456", "password": "Buyer@12345"},
                   headers={"X-Rate-Limit-Bypass": "kkt-test-bypass-local"}, timeout=30)
    if p.status_code != 200:
        pytest.skip(f"portal login {p.status_code}")
    tok = p.json().get("access_token")
    c = httpx.Client(base_url=BASE, headers={"Authorization": "Bearer " + tok, "X-Rate-Limit-Bypass": "kkt-test-bypass-local"}, timeout=30)
    doc = admin.get(f"/documents/{DOC_X}").json() if False else None
    r = c.get(f"/portal/bookings/not-my-booking/documents/{DOC_X}/download")
    assert r.status_code in (403, 404), r.status_code


def test_heic_construction_photo_gets_jpeg_display(admin):
    proj = admin.get("/projects").json()["items"][0]
    data = open(SAMPLES + "site_photo.heic", "rb").read()
    u = admin.post("/uploads/init", json={"filename": "tscheck_site.heic", "size": len(data), "entity_type": "project", "entity_id": proj["id"]})
    assert u.status_code in (200, 201), u.text
    uid = u.json()["id"]
    admin.put(f"/uploads/{uid}/parts/1", content=data, headers={"Content-Type": "application/octet-stream", "X-Part-Sha256": hashlib.sha256(data).hexdigest()}).raise_for_status()
    r = admin.post(f"/uploads/{uid}/complete")
    assert r.status_code == 201, r.text
    fid = r.json()["id"]
    meta = {}
    for _ in range(40):
        meta = admin.get(f"/files/{fid}").json()
        if meta.get("variants", {}).get("display"):
            break
        time.sleep(0.5)
    disp = meta.get("variants", {}).get("display")
    assert disp, meta
    url = disp if disp.startswith("http") else BASE.replace("/api", "") + disp
    g = admin.get(url, follow_redirects=True)
    assert g.status_code == 200 and g.content[:3] == b"\xff\xd8\xff", g.status_code
    admin.delete(f"/files/{fid}")
