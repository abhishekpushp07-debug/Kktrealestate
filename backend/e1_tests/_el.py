"""R10 Emergency Lock helpers. Codes are the preview test codes (also in memory/test_credentials.md)."""
import os, time, httpx
from conftest import BASE, _pw

LOCK, UNLOCK = "482915", "7391046285"
BYP = {"X-Rate-Limit-Bypass": os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN") or "kkt-test-bypass-local"}
OWNER = ("KK0001", "9876598001", "482916")
TS = ("TS7101", "9876571001", "582913")


def owner_pw():
    for l in open("/app/backend/.env"):
        if l.startswith("OWNER_BOOTSTRAP_PASSWORD="):
            return l.split("=", 1)[1].strip().strip('"')


def _post(path, body):
    for _ in range(8):
        r = httpx.post(f"{BASE}{path}", json=body, timeout=60)
        if r.status_code != 429:
            return r
        time.sleep(int(r.headers.get("retry-after", "8")) + 1)
    return r


def staff(code, phone, pin):
    return _post("/auth/staff/login", {"code": code, "phone": phone, "pin": pin})


def client(tok):
    return httpx.Client(base_url=BASE, headers={"Authorization": "Bearer " + tok}, timeout=60)


def staff_client(cred):
    r = staff(*cred)
    assert r.status_code == 200, r.text
    return client(r.json()["access_token"])


def admin_client():
    r = _post("/auth/login", {"email": "admin@kkt.in", "password": _pw()})
    assert r.status_code == 200, r.text
    return client(r.json()["access_token"])


def ensure_codes():
    o = staff_client(OWNER)
    if not o.get("/emergency-lock").json().get("set"):
        r = o.put("/emergency-lock", json={"password": owner_pw(), "lock_code": LOCK, "unlock_code": UNLOCK})
        assert r.status_code == 200, r.text
    return o


def lock():
    r = staff("", "", LOCK)
    assert r.status_code == 409 and r.json().get("code") == "LOCKED", r.text
    return r


def unlock():
    r = staff("", "", UNLOCK)
    assert r.status_code == 200 and r.json().get("unlocked") is True, r.text
    return r
