from conftest import login
def run(c, code, **f):
    r = c.post(f"/powerful/fin/{code}", json={"filters": f}); assert r.status_code == 200, (code, r.status_code, r.text[:300]); return r.json()
def drill(c, code, by, id=None, **f):
    r = c.post(f"/powerful/fin/{code}/drill", json={"by": by, "id": id, "filters": f}); assert r.status_code == 200, (code, by, r.status_code, r.text[:300]); return r.json()
