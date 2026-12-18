import httpx, uuid
from conftest import BASE, _pw, login
def admin(): return login("admin@kkt.in")
def tree(c): return c.get("/access/sections").json()
def walk(ns):
    for n in ns:
        yield n; yield from walk(n.get("children", []))
def node(c, nid):
    return next(n for n in walk(tree(c)["tree"]) if n["id"] == nid)
def codes_under(n, kind=("see","change")):
    s=set()
    for x in walk([n]):
        for k in kind: s |= set(x[k])
    return s
def make_role_user(c, perms, tag):
    suf=uuid.uuid4().hex[:6]
    r=c.post("/roles", json={"name":f"tscheck-b1-{tag}-{suf}","description":"tscheck","permissions":sorted(perms)}); assert r.status_code==201, r.text
    role=r.json(); email=f"tscheck.b1{tag}{suf}@kkt.in"
    u=c.post("/users", json={"name":f"tscheck b1 {tag}","email":email,"password":_pw(),"role_id":role["id"]}); assert u.status_code in (200,201), u.text
    return role, email
_UC={}
def ulogin(email):
    import time
    if email in _UC: return _UC[email]
    for _ in range(12):
        r=httpx.post(f"{BASE}/auth/login", json={"email":email,"password":_pw()}, timeout=30)
        if r.status_code!=429: break
        time.sleep(r.json().get("retry_after",5)+1)
    assert r.status_code==200, r.text
    _UC[email]=httpx.Client(base_url=BASE, headers={"Authorization":"Bearer "+r.json()["access_token"]}, timeout=60)
    return _UC[email]
def save(c, rid, perms):
    v=c.get(f"/roles/{rid}").json()["version"]
    return c.put(f"/roles/{rid}/sections", json={"permissions":sorted(perms),"version":v})
