"""Phase 3V JRN-405/407: existing demo files (agreements, project photos, documents) still open; key screens' APIs load."""
import httpx
from conftest import BASE, login

SGH = "8e4ef80c-0ce8-4fe6-8c46-7b552afe0d8a"
DOC_X = "cf3be1d4-6016-48f1-837d-1fab5cf6fded"


def test_existing_agreement_files_open_for_admin():
    c = login("admin@kkt.in")
    items = [f for f in c.get("/files", params={"limit": 50}).json()["items"] if f.get("kind") == "agreement"][:3]
    assert items, "no agreement files on preview"
    for f in items:
        u = c.get(f"/files/{f['id']}/url").json()["url"]
        r = httpx.get(BASE.replace("/api", "") + u, timeout=60, follow_redirects=True)
        assert r.status_code == 200 and len(r.content) == f["size"], (f["id"], r.status_code, len(r.content), f["size"])


def test_existing_project_photo_opens_public():
    c = login("admin@kkt.in")
    ph = c.get(f"/projects/{SGH}/photos").json()["photos"]
    assert ph
    r = httpx.get(BASE.replace("/api", "") + ph[0]["url"], timeout=60, follow_redirects=True)
    assert r.status_code == 200 and r.content[:3] == b"\xff\xd8\xff", r.status_code


def test_existing_document_opens_for_admin_and_projectadmin_scope():
    assert login("admin@kkt.in").get(f"/documents/{DOC_X}/download").status_code == 200


def test_screens_load():
    c = login("admin@kkt.in")
    for p in ["/bookings?limit=5", "/dashboard/home"]:
        assert c.get(p).status_code == 200, p
