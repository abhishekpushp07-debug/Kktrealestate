"""Release 8 final OA cycle (preview KKT, authorised once). State in /tmp/r8_session.json. Run with -n0, in order."""
import json, os, time, threading, secrets, httpx, pytest
from conftest import _pw
B = "http://localhost:8001/api"
OA = B + "/owner-app/v1"
F = "/tmp/r8_session.json"
S = json.load(open(F)) if os.path.exists(F) else {}
pytestmark = pytest.mark.skipif(not S.get("link"), reason="no link state")

def save():
    json.dump(S, open(F, "w"))

def H(): return {"Authorization": "Bearer " + S["device_key"]}

def test_01_poll_returns_key_exactly_once():
    ps = S["link"]["poll_secret"]
    if not S.get("device_key"):
        r = httpx.get(OA + "/link", headers={"Authorization": "Bearer " + ps})
        j = r.json() if r.headers.get("content-type", "").startswith("application/json") else {}
        if j.get("token"):
            S["device_key"] = j["token"]; save()
        assert r.status_code == 200 and j.get("token"), r.text[:200]
    r2 = httpx.get(OA + "/link", headers={"Authorization": "Bearer " + ps})
    S["second_poll"] = [r2.status_code, r2.text[:150]]; save()
    assert not (r2.status_code == 200 and r2.json().get("token")), r2.text
    print("second poll", r2.status_code, r2.text[:150])

def test_02_me_catalog_reports():
    r = httpx.get(OA + "/me", headers=H()); assert r.status_code == 200, r.text
    c = httpx.get(OA + "/catalog", headers=H()); assert c.status_code == 200, c.text
    cj = c.json(); items = cj.get("reports") or cj.get("items") or cj
    assert len(items) == 5, items
    out = {}
    for it in items:
        rr = httpx.get(f"{OA}/reports/{it['id']}", headers=H(), timeout=60)
        out[it["id"]] = (it.get("code"), rr.status_code)
        assert rr.status_code == 200 and rr.json(), (it, rr.text[:200])
    n = httpx.get(OA + "/reports/NOPE", headers=H())
    assert n.status_code == 404 and "REPORT_NOT_FOUND" in n.text, n.text
    S["first_id"] = items[0]["id"]; save()
    print("me", r.text[:150], "reports", out)

def _admin():
    return {"Authorization": "Bearer " + httpx.post(B + "/auth/login", json={"email": "admin@kkt.in", "password": _pw()}).json()["access_token"]}

def test_03_burst_140():
    rid = S["first_id"]; res, errs, staff = [], [], []
    def hit():
        try:
            r = httpx.get(f"{OA}/reports/{rid}", headers=H(), timeout=90)
            res.append((r.status_code, r.headers.get("retry-after"), r.text[:120]))
        except Exception as e: errs.append(repr(e))
    adm = _admin()
    ts = [threading.Thread(target=hit) for _ in range(140)]
    for i, t in enumerate(ts):
        t.start()
        if i in (35, 70, 105):
            staff.append(httpx.get(B + "/dashboard/home", headers=adm, timeout=90).status_code)
    for t in ts: t.join()
    codes = [r[0] for r in res]
    s429 = [r for r in res if r[0] == 429]
    print("burst", {c: codes.count(c) for c in set(codes)}, "errs", len(errs), "staff", staff, s429[:1])
    assert not errs, errs[:3]
    assert set(codes) <= {200, 429}, set(codes)
    assert all(r[1] for r in s429) and all("SLOW_DOWN" in r[2] for r in s429)
    assert staff and all(200 <= s < 300 for s in staff)

def test_04_fake_flood_real_phone_ok():
    time.sleep(61)  # let the burst's fair-use window pass
    rid = S["first_id"]; adm = _admin(); stop = time.time() + 45
    fakes, ferr, real, staff = [], [], [], []
    def fake():
        tok = "fake-" + secrets.token_urlsafe(24); cl = httpx.Client(timeout=60)
        while time.time() < stop:
            try:
                r = cl.get(f"{OA}/reports/{rid}", headers={"Authorization": "Bearer " + tok}, timeout=60)
                fakes.append(r.status_code)
            except Exception as e: ferr.append(repr(e)[:80])
            tok = "fake-" + secrets.token_urlsafe(24)
    ts = [threading.Thread(target=fake) for _ in range(320)]
    for t in ts: t.start()
    verified = False; lat = []; rc = httpx.Client(timeout=60)
    while time.time() < stop - 5:
        t0 = time.time()
        r = rc.get(f"{OA}/reports/{rid}", headers=H())
        lat.append(round(time.time() - t0, 2)); S.setdefault("all_real", []).append(r.status_code)
        if verified: real.append(r.status_code)
        elif r.status_code == 200: verified = True
        if len(real) % 5 == 0:
            staff.append(rc.get(B + "/dashboard/home", headers=adm).status_code)
        time.sleep(0.5)
    for t in ts: t.join()
    print("all_real", S.get("all_real"), "lat max", max(lat or [0]))
    ok = real.count(200) / max(1, len(real))
    print("real", {c: real.count(c) for c in set(real)}, f"{ok:.1%}", "fakes", {c: fakes.count(c) for c in set(fakes)},
          "fake errs", len(ferr), ferr[:2], "staff", {c: staff.count(c) for c in set(staff)})
    assert verified and len(real) >= 20 and ok >= 0.95
    assert set(fakes) <= {401, 429}, set(fakes)
    assert all(200 <= s < 300 for s in staff)
