"""Phase 3V r1: remaining upload surfaces end to end over HTTP (KYC, agreement, project photo + cover,
logo, staff ticket attachment, CMS media, portal service request)."""
import hashlib, os, random, time, httpx, pytest
from conftest import BASE, login

S = "/app/memory/qa/phase3v/samples/"
SGH = "8e4ef80c-0ce8-4fe6-8c46-7b552afe0d8a"
JPG = open(S + "ok_photo.jpg", "rb").read()
HEIC = open(S + "site_photo.heic", "rb").read()
ROOT = BASE[:-4]


@pytest.fixture(scope="module")
def admin():
    return login("admin@kkt.in")


@pytest.fixture(scope="module")
def portal():
    tok = os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN") or "kkt-test-bypass-local"
    H = {"X-Rate-Limit-Bypass": tok}
    r = httpx.post(f"{BASE}/portal/auth/login", json={"phone": "9431023456", "password": "Buyer@12345"}, headers=H, timeout=30)
    assert r.status_code == 200, r.text
    j = r.json()
    t = j.get("access_token") or j.get("token")
    return httpx.Client(base_url=BASE, headers={"Authorization": "Bearer " + t, **H}, timeout=60)


def _abs(u):
    return u if u.startswith("http") else ROOT + u


def upload(c, name, data, **meta):
    u = c.post("/uploads/init", json={"filename": name, "size": len(data), **meta})
    if u.status_code >= 300:
        return u
    uid = u.json()["id"]
    c.put(f"/uploads/{uid}/parts/1", content=data, headers={"Content-Type": "application/octet-stream", "X-Part-Sha256": hashlib.sha256(data).hexdigest()}).raise_for_status()
    return c.post(f"/uploads/{uid}/complete")


def opened(c, fid):
    r = c.get(f"/files/{fid}/url")
    assert r.status_code == 200, r.text
    return c.get(_abs(r.json()["url"]), follow_redirects=True)


def test_kyc_slot_heic_upload_open_replace_and_limits(admin):
    co = {"name": "tscheck kyc co", "relation": "Spouse", "phone": "9" + str(random.randint(100000000, 999999999))}
    r = admin.post("/customers", json={"full_name": f"tscheck 3v kyc {random.randint(1000,9999)}", "phone": "9" + str(random.randint(100000000, 999999999)), "co_applicants": [co]})
    assert r.status_code in (200, 201), r.text
    cust = r.json(); coid = cust["co_applicants"][0]["id"]
    meta = dict(entity_type="co_applicant", entity_id=coid, kind="kyc_aadhaar", customer_id=cust["id"])
    r1 = upload(admin, "tscheck_kyc.heic", HEIC, **meta)
    assert r1.status_code == 201, r1.text
    d = opened(admin, r1.json()["id"])
    assert d.status_code == 200 and len(d.content) == len(HEIC), (d.status_code, len(d.content))
    r2 = upload(admin, "tscheck_kyc.jpg", JPG, **meta)  # replace
    assert r2.status_code == 201, r2.text
    old = admin.get(f"/files/{r1.json()['id']}")
    assert old.status_code == 404 or old.json().get("is_active") is False, old.text  # replaced
    big = admin.post("/uploads/init", json={"filename": "big.pdf", "size": 22 * 1024 * 1024, **meta})
    assert big.status_code == 413, big.text
    txt = admin.post("/uploads/init", json={"filename": "notes.txt", "size": 20, **meta})
    assert txt.status_code in (415, 422), txt.text
    assert admin.delete(f"/files/{r2.json()['id']}").status_code == 200


def test_agreement_card_upload_open_remove(admin, portal):
    bid = portal.get("/portal/bookings").json()
    bid = (bid.get("items") if isinstance(bid, dict) else bid)[0]["id"]
    r = upload(admin, "tscheck_agreement.jpg", JPG, entity_type="booking", entity_id=bid, kind="agreement")
    assert r.status_code == 201, r.text
    fid = r.json()["id"]
    lst = admin.get("/files", params={"entity_type": "booking", "entity_id": bid, "kind": "agreement"}).json()
    lst = lst.get("items", lst) if isinstance(lst, dict) else lst
    assert any(f["id"] == fid for f in lst)
    d = opened(admin, fid)
    assert d.status_code == 200 and len(d.content) == len(JPG)
    assert admin.delete(f"/files/{fid}").status_code == 200


def test_project_photo_heic_and_cover_restored(admin):
    before = admin.get(f"/projects/{SGH}/photos").json()
    ids0, cover0 = [p["id"] for p in before["photos"]], before["cover_photo_id"]
    r = admin.post(f"/projects/{SGH}/photos", files={"file": ("tscheck_site.heic", HEIC, "application/octet-stream")})
    assert r.status_code == 201, r.text
    new = [p for p in r.json()["photos"] if p["id"] not in ids0]
    assert len(new) == 1
    g = httpx.get(_abs(new[0]["url"]), follow_redirects=True, timeout=30)
    assert g.status_code == 200 and g.content[:3] == b"\xff\xd8\xff", (g.status_code, g.headers.get("content-type"))
    c = admin.post(f"/projects/{SGH}/cover", files={"file": ("tscheck_cover.jpg", JPG, "image/jpeg")})
    assert c.status_code == 201, c.text
    cid = c.json()["cover_photo_id"]
    assert cid not in ids0
    bad = admin.post(f"/projects/{SGH}/photos", files={"file": ("notes.txt", b"hello", "text/plain")})
    assert bad.status_code == 422
    for pid in (new[0]["id"], cid):
        assert admin.delete(f"/projects/{SGH}/photos/{pid}").status_code in (200, 204)
    o = admin.put(f"/projects/{SGH}/photos/order", json={"ids": ids0, "cover_id": cover0})
    assert o.status_code == 200, o.text
    after = admin.get(f"/projects/{SGH}/photos").json()
    assert [p["id"] for p in after["photos"]] == ids0 and after["cover_photo_id"] == cover0


def test_company_logo_replace_and_restore(admin):
    co = admin.get("/settings/company").json()
    orig = co.get("logo_file_id")
    r = upload(admin, "tscheck_logo.jpg", JPG, entity_type="company", kind="logo")
    assert r.status_code == 201, r.text
    fid = r.json()["id"]
    try:
        p = admin.patch("/settings/company", json={"logo_file_id": fid})
        assert p.status_code == 200, p.text
        assert admin.get("/settings/company").json().get("logo_file_id") == fid
        assert opened(admin, fid).status_code == 200
    finally:
        back = admin.patch("/settings/company", json={"logo_file_id": orig})
        assert back.status_code == 200, back.text
    assert admin.get("/settings/company").json().get("logo_file_id") == orig


def test_cms_media_jpg_ok_heic_refused(admin):
    r = admin.post("/cms/media", files={"file": ("tscheck_cms.jpg", JPG, "image/jpeg")}, data={"caption": "tscheck"})
    assert r.status_code in (200, 201), r.text
    h = admin.post("/cms/media", files={"file": ("tscheck_cms.heic", HEIC, "image/heic")})
    assert h.status_code in (415, 422), h.text


def test_portal_sr_with_file_visible_to_staff_and_txt_refused(admin, portal):
    bid = portal.get("/portal/bookings").json()
    bid = (bid.get("items") if isinstance(bid, dict) else bid)[0]["id"]
    cat = "Payment query"
    subj = f"tscheck 3v sr {random.randint(1000,9999)}"
    r = portal.post("/portal/service-requests", data={"booking_id": bid, "category": cat, "subject": subj, "description": "tscheck attachment", "priority": "Low"}, files=[("files", ("tscheck_ok.jpg", JPG, "image/jpeg"))])
    assert r.status_code in (200, 201), r.text
    sid = r.json()["id"]
    sr = admin.get(f"/service-requests/{sid}").json()
    a = admin.get(f"/service-requests/{sid}/attachments/0")
    assert a.status_code == 200 and len(a.content) == len(JPG), (a.status_code, len(a.content))
    # staff attachment on the same ticket (resumable)
    s = upload(admin, "tscheck_staff.jpg", JPG, kind="ticket_attachment", entity_type="ticket", entity_id=sid, project_id=sr.get("project_id"))
    assert s.status_code == 201, s.text
    assert opened(admin, s.json()["id"]).status_code == 200
    assert admin.delete(f"/files/{s.json()['id']}").status_code == 200
    subj2 = subj + " txt"
    bad = portal.post("/portal/service-requests", data={"booking_id": bid, "category": cat, "subject": subj2, "description": "tscheck", "priority": "Low"}, files=[("files", ("tscheck_ok.jpg", JPG, "image/jpeg")), ("files", ("notes.txt", open(S + "notes.txt", "rb").read(), "text/plain"))])
    assert bad.status_code == 422, bad.text
    mine = portal.get("/portal/service-requests").json()
    mine = mine.get("items", mine) if isinstance(mine, dict) else mine
    assert not any(x.get("subject") == subj2 for x in mine)
