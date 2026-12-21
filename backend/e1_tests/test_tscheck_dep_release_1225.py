"""DEP + LOGO1 (release 12.2.5): health, owner-app link paths, body cap, Range guard, brand files, surfaces off."""
import io, struct, time, zlib, socket, uuid, httpx, pytest

B = "http://localhost:8001/api"
F = "http://localhost:3000"


def _pw():
    for l in open("/app/backend/.env"):
        if l.startswith("DEMO_PASSWORD="):
            return l.split("=", 1)[1].strip().strip('"')


@pytest.fixture(scope="module")
def kh():
    r = httpx.post(f"{B}/auth/login", json={"email": "admin@kkt.in", "password": _pw()}, timeout=30)
    assert r.status_code == 200, r.text[:200]
    return {"Authorization": "Bearer " + r.json()["access_token"]}


# ---- health / version ----
def test_health_version():
    j = httpx.get(f"{B}/health").json()
    assert j["version"] == "12.2.5" and j["status"] == "ok", j
    assert httpx.get(f"{B}/openapi.json", timeout=30).status_code == 200


# ---- JRN-1209 sign-in paths ----
def test_email_password_login(kh):
    r = httpx.get(f"{B}/auth/me", headers=kh)
    assert r.status_code == 200, r.text[:200]


def _link(**kw):
    body = {"company_code": "KK0001", "pin": "000001", "device_id": "tscheck-dep-" + uuid.uuid4().hex[:8], "device_name": "tscheck-dep"}
    body.update(kw)
    return httpx.post(f"{B}/owner-app/v1/link", json=body, timeout=30)


def test_link_email_wrong_pin_401():
    r = _link(email="zz.app.sales.nop5@kkt.in")
    assert r.status_code == 401 and "INVALID_CREDENTIALS" in r.text, (r.status_code, r.text[:200])


def test_link_phone_wrong_pin_401():
    r = _link(phone="9876500915")
    assert r.status_code == 401 and "INVALID_CREDENTIALS" in r.text, (r.status_code, r.text[:200])


def test_link_both_identifiers_422():
    r = _link(email="zz.app.sales.nop5@kkt.in", phone="9876500915")
    assert r.status_code == 422, (r.status_code, r.text[:200])


def test_link_neither_identifier_422():
    r = _link()
    assert r.status_code == 422, (r.status_code, r.text[:200])


# ---- B3 upload body cap ----
def test_body_cap_content_length_413(kh):
    r = httpx.post(f"{B}/customers", content=b"{" + b" " * (2 * 1024 * 1024 + 10) + b"}",
                   headers={**kh, "Content-Type": "application/json"}, timeout=60)
    assert r.status_code == 413 and r.json()["error"]["code"] == "PAYLOAD_TOO_LARGE", (r.status_code, r.text[:200])


def test_body_cap_chunked_413(kh):
    def gen():
        chunk = b" " * 65536
        for _ in range(48):  # 3 MB, no Content-Length
            yield chunk
    try:
        r = httpx.post(f"{B}/customers", content=gen(), headers={**kh, "Content-Type": "application/json"}, timeout=60)
    except httpx.HTTPError as e:  # server may close early after refusing
        pytest.fail(f"connection error before a response: {e!r}")
    assert "content-length" not in {k.lower() for k in r.request.headers}
    assert r.status_code == 413 and r.json()["error"]["code"] == "PAYLOAD_TOO_LARGE", (r.status_code, r.text[:200])


def test_small_upload_still_works():
    r = httpx.post(f"{B}/auth/staff/login", json={"code": "TS7101", "phone": "9876571001", "pin": "582913"}, timeout=30)
    assert r.status_code == 200, r.text[:200]
    h = {"Authorization": "Bearer " + r.json()["access_token"]}
    sfx = uuid.uuid4().hex[:6]
    c = httpx.post(f"{B}/customers", json={"full_name": f"tscheck-dep-{sfx}", "phone": "9" + str(int(time.time() * 1000))[-9:]}, headers=h, timeout=30)
    assert c.status_code in (200, 201), c.text[:300]
    cid = c.json().get("id") or c.json().get("customer", {}).get("id")
    pdf = b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n"
    u = httpx.post(f"{B}/documents", headers=h, timeout=60,
                   data={"entity_type": "customer", "entity_id": cid},
                   files={"file": (f"tscheck-dep-{sfx}.pdf", pdf, "application/pdf")})
    assert u.status_code in (200, 201), (u.status_code, u.text[:300])


# ---- B3b Range guard ----
PDF = f"{B}/admin/docs/technical.pdf"


def test_range_single_206(kh):
    r = httpx.get(PDF, headers={**kh, "Range": "bytes=0-99"}, timeout=60)
    assert r.status_code == 206 and len(r.content) == 100, (r.status_code, len(r.content))


@pytest.mark.parametrize("rng", ["bytes=0-1,5-9", "bytes=0-" + "9" * 120, "bytes=abc", "items=0-5"])
def test_range_refused_416(kh, rng):
    t = time.time()
    r = httpx.get(PDF, headers={**kh, "Range": rng}, timeout=30)
    dt = time.time() - t
    assert r.status_code == 416 and r.json()["error"]["code"] == "RANGE_NOT_SATISFIABLE", (r.status_code, r.text[:200])
    assert dt < 1.0, dt


# ---- brand files ----
def _png_info(b):
    assert b[:8] == b"\x89PNG\r\n\x1a\n"
    w, h, depth, ctype = struct.unpack(">IIBB", b[16:26])
    return w, h, ctype


def test_brand_files():
    for f in ("kkt_logo_day.webp", "kkt_logo_night.webp"):
        r = httpx.get(f"{F}/brand/{f}", timeout=30)
        assert r.status_code == 200 and r.content[:4] == b"RIFF" and r.content[8:12] == b"WEBP", (f, r.status_code)
    r = httpx.get(f"{F}/brand/kkt_logo_ruby_master.png", timeout=30)
    assert r.status_code == 200
    w, h, ctype = _png_info(r.content)
    assert ctype in (4, 6), ctype  # alpha
    assert abs(w - 1320) <= 20 and abs(h - 519) <= 20, (w, h)


# ---- public surfaces off ----
@pytest.mark.parametrize("p", ["/public/site", "/public/projects", "/portal/me"])
def test_public_surfaces_off(p):
    r = httpx.get(f"{B}{p}", timeout=30)
    assert r.status_code == 404, (p, r.status_code, r.text[:200])


def test_portal_login_off():
    r = httpx.post(f"{B}/portal/auth/login", json={"phone": "9431012345", "password": "x"}, timeout=30)
    assert r.status_code == 404, (r.status_code, r.text[:200])
