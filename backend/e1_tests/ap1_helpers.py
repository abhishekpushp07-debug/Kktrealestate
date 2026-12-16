import time
import uuid

import httpx

B = "http://localhost:8001/api"
OA = B + "/owner-app/v1"
LOCK, UNLOCK = "482915", "7391046285"
OWNER = {"code": "KK0001", "phone": "9876598001", "pin": "482916"}


def c():
    import os, random
    from dotenv import dotenv_values
    tok = os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN") or dotenv_values("/app/backend/.env").get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", "")
    ip = f"10.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 254)}, 172.69.59.121, 34.149.9.106"
    return httpx.Client(timeout=60, headers={"X-Forwarded-For": ip, "x-rate-limit-bypass": tok or ""})


def owner_token(h):
    r = h.post(B + "/auth/staff/login", json=OWNER)
    assert r.status_code == 200, r.text[:300]
    return r.json()["access_token"]


def link_and_approve(h):
    dev = "tscheck-ap1-" + uuid.uuid4().hex[:10]
    r = h.post(OA + "/link", json={"company_code": "KK0001", "phone": OWNER["phone"], "pin": OWNER["pin"],
                                    "device_id": dev, "device_name": "tscheck-ap1"})
    assert r.status_code in (200, 201, 202), r.text[:300]
    poll = r.json().get("poll_secret")
    assert poll, r.text[:300]
    tok = owner_token(h)
    ah = {"Authorization": "Bearer " + tok}
    links = h.get(B + "/owner-app/admin/links", headers=ah).json()
    mine = [x for x in links["pending"] if x.get("device_id_last4") == dev[-4:]]
    assert mine, links
    lid = mine[-1].get("id") or mine[-1].get("lid") or mine[-1].get("link_id")
    r = h.post(B + f"/owner-app/admin/links/{lid}/approve", headers=ah, json={})
    assert r.status_code == 200, r.text[:300]
    key = None
    for _ in range(10):
        r = h.get(OA + "/link", headers={"Authorization": "Bearer " + poll})
        body = r.json()
        key = body.get("token") or body.get("device_key")
        if key:
            break
        time.sleep(1)
    assert key, body
    return lid, key, ah


def revoke(h, lid, ah):
    return h.post(B + f"/owner-app/admin/links/{lid}/revoke", headers=ah, json={})
