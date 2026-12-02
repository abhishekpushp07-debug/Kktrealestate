"""B4-r1: Back up to Supabase now — 202, second press 409, finishes verified in both stores. Presses at most twice."""
import time, httpx
BASE = "http://localhost:8001/api"

def test_b4r1_backup_now():
    r = httpx.post(f"{BASE}/auth/login", json={"email": "tscheck.b2owner@kkt.in", "password": "Kkt@12345"}, timeout=30)
    assert r.status_code == 200
    c = httpx.Client(base_url=BASE, headers={"Authorization": "Bearer " + r.json()["access_token"]}, timeout=60)
    a = c.post("/admin/backup/supabase-now", json={})
    assert a.status_code == 202, (a.status_code, a.text[:300])
    rid = a.json().get("id") or a.json().get("rid") or a.json().get("run_id")
    assert rid, a.text[:300]
    b = c.post("/admin/backup/supabase-now", json={})
    assert b.status_code == 409, (b.status_code, b.text[:300])
    assert "already running" in b.text.lower(), b.text[:300]
    st = None
    for _ in range(80):
        st = c.get(f"/admin/backup/now/{rid}").json()
        if st.get("state") not in ("running", "queued", "starting", None):
            break
        time.sleep(3)
    print("first", a.text[:200], "second", b.text[:200], "final", str(st)[:600])
    assert st["state"] == "done" and st.get("verified") is True, str(st)[:500]
    assert st["primary"]["verified"] is True and st["secondary"]["verified"] is True, str(st)[:500]
