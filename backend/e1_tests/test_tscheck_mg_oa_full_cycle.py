"""MG retest: OA1+OA2 full cycle on preview KKT (orchestrator-authorised, ONE cycle).
Depends on /tmp/mg_owner_session.json (poll_secret from POST /link) and the browser check
mg-owner-approves-pending-link having approved the row. Tests run in file order; run with -n0 (shared state)."""
import json, time, threading, httpx, pytest
from conftest import _pw
B = "http://localhost:8001/api"
OA = B + "/owner-app/v1"
ST = {}
S = json.load(open("/tmp/mg_owner_session.json")) if __import__("os").path.exists("/tmp/mg_owner_session.json") else {}
pytestmark = pytest.mark.skipif(not S.get("link"), reason="no link state file")

def owner():
    r = httpx.post(B + "/auth/staff/login", json={"code": "KK0001", "phone": "9876598001", "pin": "482916"})
    assert r.status_code == 200, r.text
    return {"Authorization": "Bearer " + r.json()["access_token"]}

def test_01_poll_returns_key_exactly_once():
    ps = S["link"]["poll_secret"]
    r = httpx.get(OA + "/link", headers={"Authorization": "Bearer " + ps})
    assert r.status_code == 200, r.text
    j = r.json(); key = j.get("token")
    json.dump({**S, "device_key": key}, open("/tmp/mg_owner_session.json", "w")) if key else None
    assert key, j
    ST["key"] = key
    json.dump({**S, "device_key": key}, open("/tmp/mg_owner_session.json", "w"))
    r2 = httpx.get(OA + "/link", headers={"Authorization": "Bearer " + ps})
    assert not (r2.status_code == 200 and r2.json().get("token")), r2.text
    ST["second"] = (r2.status_code, r2.text[:150])

def H(): return {"Authorization": "Bearer " + ST["key"]}

def test_02_me_catalog_reports():
    r = httpx.get(OA + "/me", headers=H()); assert r.status_code == 200, r.text
    c = httpx.get(OA + "/catalog", headers=H()); assert c.status_code == 200, c.text
    ids = {x["id"] for x in (c.json().get("reports") or c.json().get("items") or c.json())}
    for i in ["FIN-1", "FIN-2", "FIN-3", "INV-1", "PRJ-1"]:
        assert i in ids, ids
        rr = httpx.get(f"{OA}/reports/{i}", headers=H(), timeout=60)
        assert rr.status_code == 200 and rr.json(), (i, rr.text[:200])
    n = httpx.get(OA + "/reports/NOPE", headers=H())
    assert n.status_code == 404 and "REPORT_NOT_FOUND" in n.text, n.text

def test_03_fair_use_429_and_staff_ok():
    res, errs, staff = [], [], []
    def hit():
        try:
            r = httpx.get(OA + "/reports/FIN-1", headers=H(), timeout=60)
            res.append((r.status_code, r.headers.get("retry-after"), r.text[:120]))
        except Exception as e: errs.append(repr(e))
    tok = httpx.post(B + "/auth/login", json={"email": "admin@kkt.in", "password": _pw()}).json()["access_token"]
    ts = [threading.Thread(target=hit) for _ in range(140)]
    for i, t in enumerate(ts):
        t.start()
        if i == 70:
            staff.append(httpx.get(B + "/dashboard/home", headers={"Authorization": "Bearer " + tok}, timeout=60).status_code)
    for t in ts: t.join()
    codes = [r[0] for r in res]
    s429 = [r for r in res if r[0] == 429]
    ST["burst"] = {c: codes.count(c) for c in set(codes)}
    print("burst", ST["burst"], "errs", len(errs), "staff", staff, s429[:1])
    assert not errs, errs[:3]
    assert not [c for c in codes if c >= 500]
    assert s429 and all(r[1] for r in s429) and "SLOW_DOWN" in s429[0][2]
    assert staff and 200 <= staff[0] < 300

def test_04_unlink_ends_access():
    time.sleep(61)  # let the fair-use window pass so /unlink is not throttled
    r = httpx.post(OA + "/unlink", headers=H()); assert r.status_code in (200, 204), r.text
    m = httpx.get(OA + "/me", headers=H()); assert m.status_code == 401, m.text
    links = httpx.get(B + "/owner-app/admin/links", headers=owner()).json()
    lid = S["link"].get("id") or "f8354f22-f214-4e9c-aa9f-c498f0fd775c"
    assert all(x["id"] != lid for x in links["linked"]) and all(x["id"] != lid for x in links["pending"]), links
    print("unlink", r.status_code, "me", m.status_code, m.text[:100])
