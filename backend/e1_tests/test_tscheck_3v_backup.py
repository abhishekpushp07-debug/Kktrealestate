"""Phase 3V backup: roles refused, bad signatures refused, Owner/Super Admin download matches manifest (ONE run)."""
import hashlib, time, pytest
from conftest import BASE, login


@pytest.mark.parametrize("email", ["sales.sgh@kkt.in", "accounts@kkt.in", "projectadmin@kkt.in"])
def test_backup_refused_for_non_owner(email):
    c = login(email)
    assert c.post("/admin/backup/now").status_code == 403
    assert c.get("/admin/backup/now/x").status_code == 403


def test_bad_signature_refused():
    c = login("admin@kkt.in")
    assert c.get("/admin/backup/dl/x", params={"exp": 1, "sig": "bad"}).status_code == 403
    assert c.get("/admin/backup/dl/x", params={"exp": int(time.time()) + 600, "sig": "forged"}).status_code == 403


def test_last_backup_verified():
    j = login("admin@kkt.in").get("/admin/backups").json()
    assert j.get("last_backup"), j
    assert any(a.get("has_manifest") for a in j["archives"])


def test_download_backup_now_matches_manifest():
    c = login("admin@kkt.in")
    r = c.post("/admin/backup/now")
    assert r.status_code == 202, r.text
    rid = r.json()["id"]
    st = {}
    for _ in range(120):
        st = c.get(f"/admin/backup/now/{rid}").json()
        if st.get("url") or st.get("state") in ("failed", "error"):
            break
        time.sleep(2)
    assert st.get("url"), st
    assert st["expires_at"] - time.time() <= 905
    import httpx
    d = httpx.get(BASE.replace("/api", "") + st["url"], timeout=300)
    assert d.status_code == 200, d.status_code
    sha = hashlib.sha256(d.content).hexdigest()
    want = st.get("sha256") or (st.get("manifest") or {}).get("sha256")
    assert want, st
    assert sha == want, (sha, want)
    # foreign signature on a real rid
    bad = st["url"].split("sig=")[0] + "sig=" + "0" * 64
    assert httpx.get(BASE.replace("/api", "") + bad, timeout=30).status_code == 403
