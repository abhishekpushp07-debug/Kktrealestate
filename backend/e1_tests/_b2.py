import random
import re
import time

import httpx

BASE = "http://localhost:8001/api"
PW = "Kkt@12345"
OWNER, VIEW, VIEW2, ACC = ("tscheck.b2owner@kkt.in", "tscheck.b2view@kkt.in", "tscheck.b2view2@kkt.in", "accounts@kkt.in")
P5_WORDS = re.compile(r"(?<!No-)\bP5\b(?! Projects)|\bcash\b", re.I)


_C = {}


def client(email, pw=PW):
    if email in _C:
        return _C[email]
    for _ in range(6):
        r = httpx.post(f"{BASE}/auth/login", json={"email": email, "password": pw}, timeout=30)
        if r.status_code != 429:
            break
        time.sleep(r.json().get("retry_after", 5) + 1)
    r = httpx.post(f"{BASE}/auth/login", json={"email": email, "password": pw}, timeout=30)
    if r.status_code != 200 and email == ACC:
        for line in open("/app/backend/.env"):
            if line.startswith("DEMO_PASSWORD="):
                r = httpx.post(f"{BASE}/auth/login", json={"email": email, "password": line.split("=", 1)[1].strip().strip('"')}, timeout=30)
    assert r.status_code == 200, r.text
    _C[email] = httpx.Client(base_url=BASE, headers={"Authorization": "Bearer " + r.json()["access_token"]}, timeout=120)
    return _C[email]


def new_customer(c, tag):
    body = {"full_name": f"tscheck-b2-{tag}-{random.randint(10000, 99999)}", "phone": "9" + str(random.randint(100000000, 999999999))}
    r = c.post("/customers", json=body)
    assert r.status_code in (200, 201), r.text
    return r.json()


def wait_export(c, fmt, filters=None):
    r = c.post("/history/exports", json={"format": fmt, "filters": filters or {}})
    assert r.status_code in (200, 201, 202), r.text
    jid = r.json().get("id") or r.json().get("job_id")
    for _ in range(300):
        s = c.get(f"/history/exports/{jid}").json()
        if s.get("status") in ("done", "ready", "complete", "completed"):
            break
        assert s.get("status") not in ("failed", "error", "stopped"), s
        time.sleep(1)
    f = c.get(f"/history/exports/{jid}/file")
    assert f.status_code == 200, f.text[:300]
    return f.content
