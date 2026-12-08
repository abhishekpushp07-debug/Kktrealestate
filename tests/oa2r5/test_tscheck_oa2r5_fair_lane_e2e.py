"""OA2-r5 e2e retest on preview (public URL): fair owner-app lane. Made-up bearer floods must not starve the real linked
Owner phone (>=95 % 200), fakes get only 401 LINK_REVOKED / 429 SLOW_DOWN, 0x5xx, website stays 2xx.
ONE link cycle (KKT Owner staff login KK0001, device TEST_e2e-oa2r5), unlinked at the end.
Lives outside /app/backend on purpose (uvicorn --reload watches backend). Run: pytest -n 0 -s -p no:cacheprovider."""
import json, os, secrets, threading, time
from concurrent.futures import ThreadPoolExecutor

import pytest
import requests

BASE = (os.environ.get("OA_TARGET") or os.environ["REACT_APP_BACKEND_URL"]).rstrip("/")  # OA_TARGET=http://localhost:8001 isolates the app from the Cloudflare edge
B = BASE + "/api"
OA = B + "/owner-app/v1"
STATE_FILE = "/tmp/oa2r5_session.json"
ST = json.load(open(STATE_FILE)) if os.path.exists(STATE_FILE) else {}
OWNER = {"code": "KK0001", "phone": "9876598001", "pin": "482916"}
DEVICE = {"device_id": "e2e-oa2r5-device-0005", "device_name": "TEST_e2e-oa2r5"}
FLOOD_S = int(os.environ.get("FLOOD_S") or 40)
THREADS = int(os.environ.get("THREADS") or 80)
BOT_PAUSE = float(os.environ.get("BOT_PAUSE") or 0)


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


def _code(r):
    try:
        j = r.json()
        return j.get("code") or (j.get("error") or {}).get("code")
    except Exception:
        return "NONJSON:" + r.text[:40].replace("\n", " ")


# Health: build 248d43e, status ok, start-up done
def test_00_health_build():
    j = requests.get(B + "/health", timeout=30).json()
    print("health", j.get("status"), j.get("build"), j.get("startup"))
    assert j["status"] == "ok" and j["build"] == "248d43e" and j["startup"]["done"] is True
    oh = requests.get(OA + "/health", timeout=30)
    assert oh.status_code == 200 and oh.json()["ok"] is True, oh.text


# One link cycle: link -> owner approves -> key once (no linked device to reuse)
def test_01_link_approve_claim():
    if ST.get("key"):
        pytest.skip("already linked")
    r = requests.post(OA + "/link", json={"company_code": OWNER["code"], "phone": OWNER["phone"], "pin": OWNER["pin"], **DEVICE}, timeout=30)
    assert r.status_code == 200, r.text
    ST["poll"] = r.json()["poll_secret"]
    _save()
    p = requests.get(OA + "/link", headers={"Authorization": "Bearer " + ST["poll"]}, timeout=30)
    assert p.status_code == 401 and "LINK_PENDING" in p.text, p.text
    oh = owner_h()
    links = requests.get(B + "/owner-app/admin/links", headers=oh, timeout=30).json()
    mine = [x for x in links["pending"] if x.get("device_name") == DEVICE["device_name"]]
    assert len(mine) == 1, links
    ST["link_id"] = mine[0]["id"]
    _save()
    a = requests.post(f"{B}/owner-app/admin/links/{ST['link_id']}/approve", headers=oh, json={}, timeout=30)
    assert a.status_code == 200, a.text
    k = requests.get(OA + "/link", headers={"Authorization": "Bearer " + ST["poll"]}, timeout=30)
    assert k.status_code == 200 and k.json().get("token"), k.text
    ST["key"] = k.json()["token"]
    _save()
    print("linked", ST["link_id"])


# Regression at normal pace: /me, /catalog, every report, NOPE 404, health
def test_02_normal_flow():
    me = requests.get(OA + "/me", headers=H(), timeout=30)
    assert me.status_code == 200, me.text
    c = requests.get(OA + "/catalog", headers=H(), timeout=60)
    assert c.status_code == 200, c.text
    codes = sorted({x["code"] for x in c.json()["reports"]})
    print("catalog", codes)
    assert "FIN-1" in codes
    for code in codes:
        rr = requests.get(f"{OA}/reports/{code}", headers=H(), timeout=90)
        print("report", code, rr.status_code, len(rr.content))
        assert rr.status_code == 200, (code, rr.text[:200])
    assert requests.get(OA + "/reports/NOPE", headers=H(), timeout=30).status_code == 404
    assert requests.get(OA + "/health", headers=H(), timeout=30).status_code == 200


# Known-bad: a made-up token that got 401 gets the same 401 LINK_REVOKED again; /v1/health still answered normally
def test_03_known_bad_same_body_and_health():
    fake = secrets.token_urlsafe(32)
    h = {"Authorization": "Bearer " + fake}
    r1 = requests.get(OA + "/reports/FIN-1", headers=h, timeout=30)
    r2 = requests.get(OA + "/reports/FIN-1", headers=h, timeout=30)
    r3 = requests.get(OA + "/me", headers=h, timeout=30)
    print("r1", r1.status_code, r1.text, "\nr2", r2.status_code, r2.text, "\nr3", r3.status_code, r3.text)
    assert r1.status_code == r2.status_code == r3.status_code == 401
    j1, j2, j3 = r1.json(), r2.json(), r3.json()
    for j in (j1, j2, j3):
        assert j["code"] == "LINK_REVOKED" and j["error"]["code"] == "LINK_REVOKED" and j["detail"]
    strip = lambda j: {k: v for k, v in j.items() if k != "request_id"} | {"error": {k: v for k, v in j["error"].items() if k != "request_id"}}
    print("keys r1", sorted(j1), sorted(j1["error"]), "r2", sorted(j2), sorted(j2["error"]))
    assert strip(j1) == strip(j2) == strip(j3), (j1, j2, j3)
    hh = requests.get(OA + "/health", headers=h, timeout=30)
    print("health with bad token", hh.status_code, hh.text[:200])
    assert hh.status_code == 200 and hh.json()["ok"] is True


def _website(tok, stop, out):
    s = requests.Session()
    s.headers["Authorization"] = "Bearer " + tok
    paths = ["/dashboard/home", "/bookings?limit=20", "/customers?limit=20"]
    i = 0
    while not stop.is_set():
        p = paths[i % 3]
        i += 1
        try:
            r = s.get(B + p, timeout=60)
            out.append((p, r.status_code, r.text[:80] if r.status_code >= 300 else ""))
        except Exception as e:
            out.append((p, "EXC", repr(e)[:150]))
        time.sleep(0.4)


def _real_phone(stop, out):
    s = requests.Session()
    s.headers["Authorization"] = "Bearer " + ST["key"]
    while not stop.is_set():
        t0 = time.time()
        try:
            r = s.get(OA + "/reports/FIN-1", timeout=60)
            out.append((r.status_code, _code(r) if r.status_code != 200 else None, round(time.time() - t0, 2)))
        except Exception as e:
            out.append(("EXC", repr(e)[:150], round(time.time() - t0, 2)))
        time.sleep(max(0.0, 1.0 - (time.time() - t0)))


def _flood(token_fn, label):
    for _ in range(3):  # warm-up: the real key becomes known-good
        w = requests.get(OA + "/reports/FIN-1", headers=H(), timeout=60)
        assert w.status_code == 200, w.text[:200]
    tok = admin_tok()
    stop = threading.Event()
    web, phone, errs = [], [], []
    hist, lock = {}, threading.Lock()
    deadline = time.time() + FLOOD_S

    def bot(i):
        s = requests.Session()
        n = 0
        while time.time() < deadline:
            k = token_fn(i, n)
            n += 1
            try:
                r = s.get(OA + "/reports/FIN-1", headers={"Authorization": "Bearer " + k}, timeout=60)
                c = _code(r)
                ra = r.headers.get("retry-after")
                key = (r.status_code, c, bool(ra))
            except Exception as e:
                key = ("EXC", type(e).__name__, False)
                errs.append(repr(e)[:150])
            with lock:
                hist[key] = hist.get(key, 0) + 1
            if BOT_PAUSE:
                time.sleep(BOT_PAUSE)

    ws = [threading.Thread(target=_website, args=(tok, stop, web)) for _ in range(4)]
    ph = threading.Thread(target=_real_phone, args=(stop, phone))
    for t in ws:
        t.start()
    with ThreadPoolExecutor(max_workers=THREADS) as ex:
        futs = [ex.submit(bot, i) for i in range(THREADS)]
        time.sleep(2)
        ph.start()
        for f in futs:
            f.result()
    stop.set()
    ph.join()
    for t in ws:
        t.join()
    wh = {}
    for _, sc, _x in web:
        wh[sc] = wh.get(sc, 0) + 1
    ok = sum(1 for p in phone if p[0] == 200)
    print(f"\n[{label}] fake (status, code, retry-after): {hist}  total={sum(hist.values())}  conn_errs={len(errs)} {errs[:2]}")
    print(f"[{label}] real phone {ok}/{len(phone)} x200; non-200: {[p for p in phone if p[0] != 200][:10]}; max latency {max(p[2] for p in phone)}s")
    print(f"[{label}] website {wh} non-2xx: {[w for w in web if w[1] != 200][:5]}")
    snap = requests.get(B + "/health", timeout=30).json()
    print(f"[{label}] health after", snap.get("status"), {k: snap.get(k) for k in ("loadshed", "owner_lane") if k in snap})
    return hist, errs, phone, web


def _assert_flood(hist, errs, phone, web):
    assert not errs, errs[:3]
    for (sc, c, ra), n in hist.items():
        assert (sc == 401 and c == "LINK_REVOKED") or (sc == 429 and c == "SLOW_DOWN" and ra), ((sc, c, ra), n)
    assert phone and sum(1 for p in phone if p[0] == 200) / len(phone) >= 0.95, phone
    assert not [p for p in phone if p[0] == "EXC" or (isinstance(p[0], int) and p[0] >= 500)]
    assert web and all(isinstance(w[1], int) and 200 <= w[1] < 300 for w in web), [w for w in web if w[1] != 200][:5]


POOL = [secrets.token_urlsafe(32) for _ in range(500)]


# Flood A: 500 distinct made-up tokens rotated
def test_04_flood_500_rotated():
    time.sleep(61)  # reset the real device's 120/min window after test_02
    res = _flood(lambda i, n: POOL[(i * 7 + n) % 500], "500-rotated")
    ST["flood_a"] = {"fake": {str(k): v for k, v in res[0].items()}, "phone": [p[0] for p in res[2]]}
    _save()
    _assert_flood(*res)


# Flood B: every call a brand-new made-up token
def test_05_flood_never_repeating():
    time.sleep(61)
    res = _flood(lambda i, n: secrets.token_urlsafe(32), "never-repeating")
    ST["flood_b"] = {"fake": {str(k): v for k, v in res[0].items()}, "phone": [p[0] for p in res[2]]}
    _save()
    _assert_flood(*res)


# r4 regression: one-device burst of 140 answers only 200 / 429 SLOW_DOWN, never 5xx
def test_06_one_device_burst_140():
    time.sleep(61)
    barrier = threading.Barrier(140)
    out, tl = [], threading.local()

    def hit(_):
        if not hasattr(tl, "s"):
            tl.s = requests.Session()
        try:
            barrier.wait(timeout=30)
        except threading.BrokenBarrierError:
            pass
        try:
            r = tl.s.get(OA + "/reports/FIN-1", headers=H(), timeout=90)
            out.append((r.status_code, _code(r) if r.status_code != 200 else None, bool(r.headers.get("retry-after"))))
        except Exception as e:
            out.append(("EXC", repr(e)[:100], False))

    with ThreadPoolExecutor(max_workers=140) as ex:
        list(ex.map(hit, range(140)))
    h = {}
    for o in out:
        h[o] = h.get(o, 0) + 1
    print("burst140", h)
    assert all(o[0] == 200 or (o[0] == 429 and o[1] == "SLOW_DOWN" and o[2]) for o in out), h
    assert any(o[0] == 200 for o in out)


# Clean-up: unlink the one link created; key then answers 401
def test_07_unlink():
    time.sleep(3)
    r = requests.post(OA + "/unlink", headers=H(), timeout=30)
    assert r.status_code in (200, 204), r.text
    m = requests.get(OA + "/me", headers=H(), timeout=30)
    assert m.status_code == 401, m.text
    links = requests.get(B + "/owner-app/admin/links", headers=owner_h(), timeout=30).json()
    assert all(x["id"] != ST["link_id"] for x in links["linked"] + links["pending"])
    print("unlinked", ST["link_id"], m.text[:100])
