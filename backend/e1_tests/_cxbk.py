import httpx, re, uuid, random, datetime as dt
B = "http://localhost:8001/api"
_C={}
def kkt(email):
    if email in _C: return _C[email]
    r = httpx.post(B+"/auth/login", json={"email":email,"password":"Kkt@12345"}, timeout=30); assert r.status_code==200, r.text
    _C[email]=httpx.Client(base_url=B, headers={"Authorization":"Bearer "+r.json()["access_token"]}, timeout=60); return _C[email]
def ts7101():
    if "ts" in _C: return _C["ts"]
    r = httpx.post(B+"/auth/staff/login", json={"code":"TS7101","phone":"9876571001","pin":"582913"}, timeout=30); assert r.status_code==200, r.text
    _C["ts"]=httpx.Client(base_url=B, headers={"Authorization":"Bearer "+r.json()["access_token"]}, timeout=60); return _C["ts"]
def cust(c, tag):
    r = c.post("/customers", json={"full_name":f"tscheck-{tag}-{uuid.uuid4().hex[:5]}","phone":"9"+str(random.randint(100000000,999999999))})
    assert r.status_code in (200,201), r.text; return r.json()
def free_flats(c):
    return [f for f in c.get("/flats", params={"status":"Available","limit":100}).json()["items"] if f.get("bookable") and f.get("cost_ready", True)]
def body(c, tag, f):
    return {"flat_id":f["id"],"customer_id":cust(c,tag)["id"],"booking_date":dt.date.today().isoformat(),"price":{"p5":0}}
def seq(n): return int(re.findall(r"\d+", n)[-1])
