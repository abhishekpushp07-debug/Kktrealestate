"""LE1 server refusals on POST /api/owner-app/v1/link (release 12.2.4)."""
import re, time, httpx

BASE = "http://localhost:8001/api"
CREDS = open("/app/memory/test_credentials.md").read()


def _env(k):
    for l in open("/app/backend/.env"):
        if l.startswith(k + "="):
            return l.split("=", 1)[1].strip().strip('"')


OWNER_PHONE, OWNER_PIN, CODE = "9876598001", "482916", "KK0001"


def _link(body):
    return httpx.post(f"{BASE}/owner-app/v1/link", json=body, timeout=30)


def _dev(tag):
    return {"device_id": f"tscheck-le1-{tag}-{int(time.time()*1000)}", "device_name": f"tscheck-le1 {tag}"}


def _owner_web():
    r = httpx.post(f"{BASE}/auth/staff/login", json={"code": CODE, "phone": OWNER_PHONE, "pin": OWNER_PIN}, timeout=30)
    assert r.status_code == 200, r.text
    return {"Authorization": "Bearer " + r.json()["access_token"]}


def _owner_email():
    r = httpx.get(f"{BASE}/auth/me", headers=_owner_web(), timeout=30)
    j = r.json(); e = j.get("email") or j.get("user", {}).get("email")
    assert e, j
    return e


OWNER_EMAIL = None


def setup_module(_m):
    global OWNER_EMAIL
    OWNER_EMAIL = _owner_email()


def _strip(t):
    return re.sub(r'"request_id":"[^"]*"', "", t)


def test_refusals_identical_401():
    cases = {
        "unknown_email": {"company_code": CODE, "email": "tscheck-le1-nobody@example.com", "pin": OWNER_PIN},
        "email_no_pin": {"company_code": CODE, "email": "admin@kkt.in", "pin": OWNER_PIN},
        "no_app_access": {"company_code": CODE, "email": "sales@kkt.in", "pin": OWNER_PIN},
        "other_company": {"company_code": "TS7101", "email": OWNER_EMAIL, "pin": OWNER_PIN},
        "wrong_pin": {"company_code": CODE, "email": OWNER_EMAIL, "pin": "000000"},
    }
    out = {}
    for k, b in cases.items():
        r = _link({**b, **_dev(k)})
        out[k] = (r.status_code, _strip(r.text))
    print(out)
    bodies = {v for v in out.values()}
    assert len(bodies) == 1, out
    st, txt = next(iter(bodies))
    assert st == 401 and "Company code, email or PIN is wrong" in txt, out


def test_both_or_neither_422():
    for b in ({"company_code": CODE, "email": OWNER_EMAIL, "phone": OWNER_PHONE, "pin": OWNER_PIN},
              {"company_code": CODE, "pin": OWNER_PIN}):
        r = _link({**b, **_dev("422")})
        print(r.status_code, r.text[:200])
        assert r.status_code == 422, r.text
        assert "detail" in r.json() and isinstance(r.json()["detail"], str), r.text


def test_old_phone_body_pending_then_reject_and_no_pin_in_history():
    d = _dev("oldbody")
    r = _link({"company_code": CODE, "phone": OWNER_PHONE, "pin": OWNER_PIN, **d})
    assert r.status_code == 200, r.text
    assert r.json().get("poll_secret"), r.text
    h = _owner_web()
    ls = httpx.get(f"{BASE}/owner-app/admin/links", headers=h, timeout=30).json()
    mine = [x for x in ls["pending"] if x.get("device_name") == d["device_name"]]
    assert mine, ls
    rr = httpx.post(f"{BASE}/owner-app/admin/links/{mine[0]['id']}/reject", json={}, headers=h, timeout=30)
    assert rr.status_code in (200, 204), rr.text
    hist = httpx.get(f"{BASE}/history", params={"limit": 100}, headers=h, timeout=60)
    assert hist.status_code == 200, hist.text
    txt = hist.text
    assert OWNER_PIN not in txt, "PIN found in history"
    assert not re.search(r'"pin"\s*:\s*"\d', txt), "pin field in history"
