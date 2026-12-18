"""B4: Back up to Supabase now, parts manifest, retention line, access/privacy."""
import glob, os, random, time, httpx, pytest

BASE = "http://localhost:8001/api"
PW = [l.split("=", 1)[1].strip().strip('"') for l in open("/app/backend/.env") if l.startswith("DEMO_PASSWORD=")][0]
LIMIT = 45 * 1024 * 1024


def H():
    return {"X-Forwarded-For": f"10.{random.randint(1,250)}.{random.randint(1,250)}.{random.randint(1,250)}"}


def client(email):
    r = httpx.post(f"{BASE}/auth/login", json={"email": email, "password": PW}, headers=H(), timeout=30)
    assert r.status_code == 200, r.text
    return httpx.Client(base_url=BASE, headers={"Authorization": "Bearer " + r.json()["access_token"], **H()}, timeout=120)


def secrets():
    vals = set()
    for p in glob.glob("/proc/[0-9]*/environ"):
        try:
            env = open(p, "rb").read().split(b"\0")
        except Exception:
            continue
        for kv in env:
            k, _, v = kv.decode(errors="ignore").partition("=")
            if k.startswith("SUPABASE") and any(s in k for s in ("KEY", "SECRET", "TOKEN")) and len(v) > 12:
                vals.add(v)
    return vals


@pytest.fixture(scope="module")
def owner():
    return client("tscheck.b2owner@kkt.in")


@pytest.fixture(scope="module")
def run(owner):
    r = owner.post("/admin/backup/supabase-now", json={})
    assert r.status_code == 202, r.text
    rid = r.json()["id"]
    r2 = owner.post("/admin/backup/supabase-now", json={})
    assert r2.status_code == 409 and "already running" in r2.text, r2.text
    seen = set()
    for _ in range(120):
        s = owner.get(f"/admin/backup/now/{rid}").json()
        seen.add((s.get("progress") or {}).get("stage"))
        if s["state"] != "running":
            break
        time.sleep(3)
    return rid, s, seen


def test_backup_now_verified_and_history(owner, run):
    rid, s, seen = run
    assert s["state"] == "done" and s["verified"], s
    assert s["primary"]["verified"] and s["secondary"]["verified"], s
    assert len(seen) >= 2, seen
    h = owner.get("/history", params={"q": rid}).text
    if rid not in h:
        h = owner.get("/history").text
    assert "admin.backup.supabase_now" in h or rid in h


def test_parts_manifest(owner, run):
    rid, s, _ = run
    L = owner.get(f"/admin/backup/supabase/{rid}/links")
    assert L.status_code == 200, L.text
    j = L.json()
    assert j["expires_in"] <= 900 and j["manifest"].startswith("https://")
    assert len(j["parts"]) == s["secondary"]["n_parts"]
    assert sum(p["size"] for p in j["parts"]) == s["size"]
    for p in j["parts"]:
        assert p["size"] <= LIMIT and len(p["sha256"]) == 64
    assert len(s["sha256"]) == 64


def test_retention_line(owner):
    off = owner.get("/admin/ops").json()["backup"]["offsite"]
    assert isinstance(off["kept_days"], int)
    assert off["kept_short"] == (off["kept_days"] < 7)
    assert "plan 100 GB (set by SUPABASE_PLAN_GB)" == off["plan"]


@pytest.mark.parametrize("email", ["accounts@kkt.in", "tscheck.b3email@kkt.in", "sales@kkt.in"])
def test_forbidden_users(owner, email):
    rid = owner.get("/admin/ops").json()["backup"]["offsite"]["last"]["id"]
    c = client(email)
    assert c.post("/admin/backup/supabase-now", json={}).status_code == 403
    assert c.get(f"/admin/backup/supabase/{rid}/links").status_code == 403
    assert c.get(f"/admin/backup/now/{rid}").status_code == 403


def test_no_secrets_in_responses(owner, run):
    rid, _, _ = run
    sec = secrets()
    body = owner.get("/admin/ops").text + owner.get(f"/admin/backup/now/{rid}").text + \
        owner.get(f"/admin/backup/supabase/{rid}/links").text
    assert sec, "could not read supabase secret values from process env"
    for v in sec:
        assert v not in body
