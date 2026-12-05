import subprocess, time, httpx
from conftest import BASE, _pw
def _c():
    r = httpx.post(f"{BASE}/auth/login", json={"email":"admin@kkt.in","password":_pw()}, timeout=30)
    return httpx.Client(base_url=BASE, headers={"Authorization":"Bearer "+r.json()["access_token"]}, timeout=60)
def _up():
    for _ in range(60):
        try:
            if httpx.get(f"{BASE}/health", timeout=3).status_code < 500: return
        except Exception: pass
        time.sleep(2)
def test_restart_mid_build(api):
    c = _c()
    r = c.post("/universal/books", json={"preset": "project", "format": "pdf", "filters": {"scale": "exact", "compare": "custom", "compare_date": "2026-0%d-1%d" % (time.time_ns()%9+1, time.time_ns()%9)}})
    assert r.status_code == 202, r.text; j = r.json()
    if j["status"] == "done": import pytest; pytest.skip("cache hit")
    subprocess.run(["sudo","supervisorctl","restart","backend"], check=True, capture_output=True)
    _up(); c = _c()
    s = c.get(f"/universal/books/{j['id']}").json()
    assert s["status"] == "stopped" and s["message"] == "Build stopped — try again", s
    assert c.get(f"/universal/books/{j['id']}/file").status_code == 409
    r2 = c.post("/universal/books", json={"preset": "finance", "format": "pdf", "filters": {}}); j2 = r2.json()
    t0 = time.time()
    while j2["status"] == "running" and time.time()-t0 < 120: time.sleep(1); j2 = c.get(f"/universal/books/{j2['id']}").json()
    assert j2["status"] == "done"
    assert c.get(f"/universal/books/{j2['id']}/file").content[:4] == b"%PDF"
