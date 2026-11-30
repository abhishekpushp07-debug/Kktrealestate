import random, httpx, threading
BASE = "http://localhost:8001/api"
PW = [l.split("=", 1)[1].strip().strip('"') for l in open("/app/backend/.env") if l.startswith("DEMO_PASSWORD=")][0]
CODE = "KK0001"
ROLE = "cda6ef9e-3778-4131-b312-6bee23f1aa81"  # tscheck-b3 FIN-2 only
GOOD_PIN = "583917"
GOOD_PIN2 = "740362"


def ip():
    return f"10.{random.randint(1,250)}.{random.randint(1,250)}.{random.randint(1,250)}"


def H():
    return {"X-Forwarded-For": ip()}


def email_client(email):
    r = httpx.post(f"{BASE}/auth/login", json={"email": email, "password": PW}, headers=H(), timeout=30)
    assert r.status_code == 200, r.text
    return httpx.Client(base_url=BASE, headers={"Authorization": "Bearer " + r.json()["access_token"], **H()}, timeout=60)


def phone():
    return "98" + str(random.randint(10000000, 99999999))


def request(code, name, ph, pin, confirm=None, hdr=None):
    return httpx.post(f"{BASE}/auth/staff/request", json={"code": code, "name": name, "phone": ph, "pin": pin,
                      "confirm_pin": confirm or pin}, headers=hdr or H(), timeout=30)


def pin_login(code, ph, pin):
    return httpx.post(f"{BASE}/auth/staff/login", json={"code": code, "phone": ph, "pin": pin}, headers=H(), timeout=30)


def find_req(sa, ph, status="pending"):
    for r in sa.get("/staff/requests", params={"status": status}).json()["items"]:
        if r["phone"] == ph:
            return r


def new_staff(sa, tag):
    """Request + approve a fresh tscheck phone login; returns (phone, user_id)."""
    ph = phone()
    r = request(CODE, f"tscheck-b3 {tag} {ph[-4:]}", ph, GOOD_PIN); assert r.status_code == 201, r.text
    req = find_req(sa, ph); assert req
    a = sa.post(f"/staff/requests/{req['id']}/approve", json={"role_id": ROLE}); assert a.status_code == 200, a.text
    return ph, a.json()["user_id"]


def tok_client(tok):
    return httpx.Client(base_url=BASE, headers={"Authorization": "Bearer " + tok, **H()}, timeout=60)
