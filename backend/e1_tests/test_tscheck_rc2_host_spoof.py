"""RC2: spoofed Host can't switch Supabase off; demo login refused on billpe hosts, allowed on preview."""
import glob, httpx
from conftest import BASE
from _h3j import admin


def _sb():
    s = admin().get("/admin/ops").json()["supabase_storage"]
    return s


LOGS = "/var/log/supervisor/backend.err.log"


PREVIEW = "https://hindu-oa2-preview--14w2803g.preview.emergentagent.com/api"


def _warm():
    import time
    with httpx.Client(base_url=PREVIEW, timeout=60) as c:
        t = c.post("/auth/login", json={"email": "admin@kkt.in", "password": "Kkt@12345"}).json()
        tok = t.get("access_token") or t.get("token")
        c.get("/admin/ops", headers={"Authorization": f"Bearer {tok}"}, cookies=c.cookies)
    for _ in range(20):
        if _sb().get("routing"): return
        time.sleep(1)


def test_spoof_host_keeps_supabase_on():
    import os
    _warm()
    start = {f: os.path.getsize(f) for f in glob.glob("/var/log/supervisor/backend.*.log")}
    assert _sb().get("routing") is True, _sb()
    for h in ("www.billpe.com", "evil.example.io"):
        r = httpx.post(f"{BASE}/auth/login", json={"email": "nobody@x.in", "password": "x"},
                       headers={"Host": h, "X-Forwarded-Host": h}, timeout=30)
        assert r.status_code == 401, r.text
        httpx.get(f"{BASE}/projects", headers={"Host": h, "X-Forwarded-Host": h}, timeout=30)
    s = _sb()
    assert s["connected"] and s["routing"] and s["media_folder"] == "preview", s
    new = ""
    for f, n in start.items():
        with open(f, errors="ignore") as fh:
            fh.seek(n); new += fh.read()
    assert "staying on Emergent" not in new and "supabase off" not in new, new[-800:]


def test_demo_login_refused_on_billpe():
    for h in ("www.billpe.com", "billpe.com"):
        r = httpx.post(f"{BASE}/auth/login", json={"email": "admin@kkt.in", "password": "Kkt@12345"},
                       headers={"Host": h, "X-Forwarded-Host": h}, timeout=30)
        assert r.status_code == 401 and r.json().get("code") == "DEMO_LOGIN_DISABLED", (h, r.text)
    p = "flat-ledger-11--18pq6xp9.preview.emergentagent.com"
    r = httpx.post(f"{BASE}/auth/login", json={"email": "admin@kkt.in", "password": "Kkt@12345"},
                   headers={"Host": p, "X-Forwarded-Host": p}, timeout=30)
    assert r.status_code == 200, r.text
