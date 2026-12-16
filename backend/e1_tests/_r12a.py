import httpx, uuid, random, datetime as dt
B = "http://localhost:8001/api"
_C = {}
def kkt(email):
    if email not in _C:
        r = httpx.post(B + "/auth/login", json={"email": email, "password": "Kkt@12345"}, timeout=30)
        assert r.status_code == 200, r.text[:200]
        _C[email] = httpx.Client(base_url=B, headers={"Authorization": "Bearer " + r.json()["access_token"]}, timeout=120)
    return _C[email]
def staff(code, phone, pin="582913"):
    k = code + phone
    if k not in _C:
        r = httpx.post(B + "/auth/staff/login", json={"code": code, "phone": phone, "pin": pin}, timeout=30)
        assert r.status_code == 200, r.text[:200]
        _C[k] = httpx.Client(base_url=B, headers={"Authorization": "Bearer " + r.json()["access_token"]}, timeout=120)
    return _C[k]
def ts7101(): return staff("TS7101", "9876571001")
def ts7202(): return staff("TS7202", "9876572002")
def items(j): return j if isinstance(j, list) else (j.get("items") or [])
