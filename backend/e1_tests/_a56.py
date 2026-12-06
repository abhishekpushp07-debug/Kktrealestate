import httpx, re, io
BASE = "http://localhost:8001/api"
P5 = re.compile(r"\bP5\b|\bCash\b|\bCounter\b", re.I)
FY = {"from_date": "2026-04-01", "to_date": None}
_C = {}
def login(e):
    if e not in _C:
        r = httpx.post(f"{BASE}/auth/login", json={"email": e, "password": "Kkt@12345"}, timeout=30)
        assert r.status_code == 200, (e, r.text[:200])
        _C[e] = httpx.Client(base_url=BASE, headers={"Authorization": "Bearer " + r.json()["access_token"]}, timeout=90)
    return _C[e]
def pw(c, code, **f):
    return c.post(f"/powerful/{code[:3].lower()}/{code}", json={"filters": f})
def ok(c, code, **f):
    r = pw(c, code, **f); assert r.status_code == 200, (code, r.status_code, r.text[:200]); return r.json()
def classic(c, key, **p):
    r = c.get(f"/reports/v3/{key}", params=p); assert r.status_code == 200, (key, r.text[:200]); return r.json()
def fy(c, key):
    d = classic(c, key)["defaults"]; return d["period_from"], d["period_to"]
