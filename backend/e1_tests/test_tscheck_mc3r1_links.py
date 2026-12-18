"""MC3-r1: A's own signed file links open; cross-company/tampered refused; KKT still opens; no-user links for A."""
import base64, hashlib, hmac, json, uuid, httpx
from _mc3 import cli, cid, API, DB, _pid


def _bypass():
    env = dict(l.split("=", 1) for l in open(f"/proc/{_pid()}/environ").read().split("\0") if "=" in l)
    return {"x-rate-limit-bypass": env.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", "")}
from test_tscheck_mc3_reports_files import _upload

BASE = API.removesuffix("/api")


def _secret():
    for l in open("/app/backend/.env"):
        if l.startswith("JWT_SECRET="):
            return l.split("=", 1)[1].strip().strip('"')


def _signed(c, name):
    f = _upload(c, name)
    fid = f.get("id") or f.get("file", {}).get("id")
    u = c.get(f"/files/{fid}/url")
    assert u.status_code == 200, u.text[:200]
    return fid, u.json()["url"]


def test_own_signed_links_open_and_foreign_refused():
    a, b, k = cli("A"), cli("B"), cli("kkt")
    fid, url = _signed(a, "tscheck-mc3r1-a-" + uuid.uuid4().hex[:6])
    r0 = httpx.get(BASE + url, timeout=60, follow_redirects=True)
    print("A no-session", r0.status_code, r0.content[:8])
    assert r0.status_code == 200 and r0.content.startswith(b"%PDF"), (r0.status_code, r0.text[:200])
    r1 = a.get(url.removeprefix("/api"), follow_redirects=True)
    assert r1.status_code == 200 and r1.content == r0.content
    bfid, _ = _signed(b, "tscheck-mc3r1-b-" + uuid.uuid4().hex[:6])
    r2 = httpx.get(BASE + url.replace(fid, bfid), timeout=60)
    assert r2.status_code == 403, r2.status_code
    r3 = httpx.get(BASE + url.replace("c=" + cid("TS7101"), "c=" + cid("TS7202")), timeout=60)
    assert r3.status_code == 403, r3.status_code
    _, kurl = _signed(k, "tscheck-mc3r1-k-" + uuid.uuid4().hex[:6])
    r4 = httpx.get(BASE + kurl, timeout=60, follow_redirects=True)
    assert r4.status_code == 200 and r4.content.startswith(b"%PDF"), r4.status_code


def test_no_user_links_for_a_resolve():
    a, acid = cli("A"), cid("TS7101")
    bk = a.get("/bookings", params={"page_size": 1}).json()["items"][0]
    g = a.post("/docgen/generate", json={"type": "statement", "booking_id": bk["id"]})
    assert g.status_code in (200, 201), g.text[:300]
    sh = a.post(f"/docgen/{g.json()['id']}/share")
    assert sh.status_code in (200, 201), sh.text[:200]
    assert httpx.get(BASE + sh.json()["url"], timeout=60).status_code == 200
    v = DB.doc_verifications.find_one({"company_id": acid})
    assert v, "no TS7101 verification code"
    r = httpx.get(f"{API}/public/verify/{v['code']}", headers=_bypass(), timeout=30)
    assert r.status_code == 200, r.text[:200]
    j = r.json()
    assert j["valid"] and j["number"] == v["number"]
    print("verify keys", sorted(j))
    assert not ({"amount", "customer", "customer_name", "phone", "booking_id"} & set(j)), j
    visit = DB.site_visits.find_one({"company_id": acid, "status": {"$nin": ["Completed", "No-show"]}})
    assert visit, "no TS7101 visit"
    raw = base64.urlsafe_b64encode(json.dumps({"t": "visit", "v": visit["id"]}, separators=(",", ":")).encode()).decode().rstrip("=")
    tok = f"{raw}.{hmac.new(_secret().encode(), raw.encode(), hashlib.sha256).hexdigest()[:24]}"
    rv = httpx.get(f"{API}/public/site-visits/{tok}", headers=_bypass(), timeout=30)
    assert rv.status_code == 200, rv.text[:200]
