"""OA2-r4 e2e retest on preview (public URL): owner-app lane — bursts answer only 200/429 SLOW_DOWN+Retry-After, 0x5xx,
website calls stay 2xx. ONE link cycle (KKT Owner staff login KK0001), unlinked at the end. Run with -n0 -p no:xdist (shared state)."""
import json, os, random, string, threading, time
from concurrent.futures import ThreadPoolExecutor

import pytest
import requests

BASE = os.environ["REACT_APP_BACKEND_URL"].rstrip("/")
B = BASE + "/api"
OA = B + "/owner-app/v1"
STATE_FILE = "/tmp/oa2r4_session.json"
ST = json.load(open(STATE_FILE)) if os.path.exists(STATE_FILE) else {}
OWNER = {"code": "KK0001", "phone": "9876598001", "pin": "482916"}


def _pw():
    for line in open("/app/backend/.env"):
        if line.startswith("TEST_PASSWORD="):
            return line.split("=", 1)[1].strip().strip('"')


def _save():
    json.dump(ST, open(STATE_FILE, "w"))


def owner_h():
    r = requests.post(B + "/auth/staff/login", json=OWNER, timeout=30)
    assert r.status_code == 200, r.text
    return {"Authorization": "Bearer " + r.json()["access_token"]}


def admin_tok():
    r = requests.post(B + "/auth/login", json={"email": "admin@kkt.in", "password": _pw()}, timeout=30)
    assert r.status_code == 200, r.text
    return r.json()["access_token"]


def H():
    return {"Authorization": "Bearer " + ST["key"]}


# Health: build d54acfe (or later docs-only commit)
def test_00_health_build():
    r = requests.get(B + "/health", timeout=30)
    j = r.json()
    print("health", j.get("status"), j.get("build"))
    assert r.status_code == 200 and j["status"] == "ok"
    assert j["build"] in ("d54acfe", "0d0a072", "ba267f4"), j["build"]
    oh = requests.get(OA + "/health", timeout=30)
    assert oh.status_code == 200 and oh.json()["ok"] is True, oh.text


# Link cycle: link → owner approves → key once
def test_01_link_approve_claim():
    if ST.get("key"):
        pytest.skip("already linked in a previous run")
    if not ST.get("poll"):
        r = requests.post(OA + "/link", json={"company_code": OWNER["code"], "phone": OWNER["phone"], "pin": OWNER["pin"],
                                              "device_id": "e2e-oa2r4-device-0001", "device_name": "TEST_e2e-oa2r4"}, timeout=30)
        assert r.status_code == 200, r.text
        ST["poll"] = r.json()["poll_secret"]
        _save()
    p = requests.get(OA + "/link", headers={"Authorization": "Bearer " + ST["poll"]}, timeout=30)
    assert p.status_code == 401 and "LINK_PENDING" in p.text, p.text
    oh = owner_h()
    links = requests.get(B + "/owner-app/admin/links", headers=oh, timeout=30).json()
    mine = [x for x in links["pending"] if x.get("device_name") == "TEST_e2e-oa2r4" and x.get("device_id_last4") == "0001"]
    assert len(mine) == 1, links
    ST["link_id"] = mine[0]["id"]
    _save()
    a = requests.post(f"{B}/owner-app/admin/links/{ST['link_id']}/approve", headers=oh, json={}, timeout=30)
    assert a.status_code == 200, a.text
    k = requests.get(OA + "/link", headers={"Authorization": "Bearer " + ST["poll"]}, timeout=30)
    assert k.status_code == 200 and k.json().get("token"), k.text
    ST["key"] = k.json()["token"]
    _save()
    k2 = requests.get(OA + "/link", headers={"Authorization": "Bearer " + ST["poll"]}, timeout=30)
    assert not k2.json().get("token"), k2.text
    print("linked", ST["link_id"])


# Regression at normal pace: /me, /catalog, FIN-1, NOPE
def test_02_normal_flow():
    me = requests.get(OA + "/me", headers=H(), timeout=30)
    assert me.status_code == 200 and me.json()["company"]["code"], me.text
    c = requests.get(OA + "/catalog", headers=H(), timeout=60)
    assert c.status_code == 200, c.text
    codes = {x["code"] for x in c.json()["reports"]}
    print("catalog codes", sorted(codes))
    assert "FIN-1" in codes
    for code in sorted(codes):
        rr = requests.get(f"{OA}/reports/{code}", headers=H(), timeout=90)
        print("report", code, rr.status_code, len(rr.content))
        assert rr.status_code == 200 and rr.json(), (code, rr.text[:200])
    n = requests.get(OA + "/reports/NOPE", headers=H(), timeout=30)
    assert n.status_code == 404, n.text


def _website_load(tok, stop, out):
    s = requests.Session()
    s.headers["Authorization"] = "Bearer " + tok
    paths = ["/dashboard/home", "/bookings?limit=20", "/dashboard/home", "/customers?limit=20"]
    i = 0
    while not stop.is_set():
        p = paths[i % len(paths)]
        i += 1
        try:
            r = s.get(B + p, timeout=60)
            out.append((p, r.status_code, r.text[:100] if r.status_code >= 300 else ""))
        except Exception as e:
            out.append((p, "EXC", repr(e)[:150]))
        time.sleep(0.3)  # realistic pace; a tight loop trips the edge (Cloudflare "Just a moment" 429)


def _burst(keys, per_key, label):
    tok = admin_tok()
    web, stop = [], threading.Event()
    wts = [threading.Thread(target=_website_load, args=(tok, stop, web)) for _ in range(6)]
    for t in wts:
        t.start()
    time.sleep(0.5)
    res, errs = [], []
    barrier = threading.Barrier(len(keys) * per_key)
    tl = threading.local()

    def hit(k):
        if not hasattr(tl, "s"):
            tl.s = requests.Session()
        try:
            barrier.wait(timeout=30)
        except threading.BrokenBarrierError:
            pass
        try:
            r = tl.s.get(OA + "/reports/FIN-1", headers={"Authorization": "Bearer " + k}, timeout=90)
            try:
                code = (r.json().get("code") or (r.json().get("error") or {}).get("code"))
            except Exception:
                code = None
            res.append((k == ST["key"], r.status_code, r.headers.get("retry-after"), code))
        except Exception as e:
            errs.append(repr(e)[:200])

    jobs = [k for k in keys for _ in range(per_key)]
    with ThreadPoolExecutor(max_workers=len(jobs)) as ex:
        list(ex.map(hit, jobs))
    time.sleep(1)
    stop.set()
    for t in wts:
        t.join()
    hist = {}
    for real, sc, ra, code in res:
        hist[(real, sc, code)] = hist.get((real, sc, code), 0) + 1
    wh = {}
    for p, sc, _ in web:
        wh[sc] = wh.get(sc, 0) + 1
    print(label, "owner-app (real_key, status, code):count", hist, "conn errors", len(errs), errs[:2])
    print(label, "website", wh, [w for w in web if w[1] != 200][:5])
    return res, errs, web


def _assert_lane(res, errs, web, allow_401_for_fake=False):
    assert not errs, errs[:3]
    bad = [r for r in res if r[1] >= 500]
    assert not bad, bad[:5]
    for real, sc, ra, code in res:
        if sc == 429:
            assert code == "SLOW_DOWN" and ra, (sc, ra, code)
        elif sc == 401:
            assert allow_401_for_fake and not real, (real, sc, code)
        else:
            assert sc == 200, (real, sc, code)
    assert web and all(isinstance(w[1], int) and 200 <= w[1] < 300 for w in web), [w for w in web if w[1] != 200][:5]


# The iteration 74-76 gap: 140 concurrent FIN-1 from one device + website load
def test_03_one_device_burst_140():
    res, errs, web = _burst([ST["key"]], 140, "one-device")
    ST["burst1"] = {"owner": [r[1] for r in res], "errs": len(errs), "web": [w[1] for w in web]}
    _save()
    _assert_lane(res, errs, web)
    assert any(r[1] == 200 for r in res) and any(r[1] == 429 for r in res)


# Many devices: 1 real key + 19 other device keys (unlinked → 401 after the lane) x 10 concurrent each
def test_04_many_devices_20x10():
    time.sleep(61)  # let the 120/min per-device report window reset
    fakes = ["".join(random.choices(string.ascii_letters + string.digits, k=43)) for _ in range(19)]
    res, errs, web = _burst([ST["key"]] + fakes, 10, "20x10")
    _assert_lane(res, errs, web, allow_401_for_fake=True)
    assert any(r[0] and r[1] == 200 for r in res)


# Repeat: 3 back-to-back one-device bursts of 140 (sustained pressure)
def test_05_repeat_bursts():
    time.sleep(61)
    for i in range(3):
        res, errs, web = _burst([ST["key"]], 140, f"repeat-{i}")
        _assert_lane(res, errs, web)


# Unlink ends access (clean-up of the one link created)
def test_06_unlink():
    time.sleep(5)
    r = requests.post(OA + "/unlink", headers=H(), timeout=30)
    assert r.status_code in (200, 204), r.text
    m = requests.get(OA + "/me", headers=H(), timeout=30)
    assert m.status_code == 401, m.text
    links = requests.get(B + "/owner-app/admin/links", headers=owner_h(), timeout=30).json()
    assert all(x["id"] != ST["link_id"] for x in links["linked"] + links["pending"])
    print("unlinked", ST["link_id"], m.text[:80])
