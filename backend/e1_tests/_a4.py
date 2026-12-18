import collections, re, io
from conftest import login
P5_WORDS = re.compile(r"\bP5\b|\bCash\b|\bCounter\b|\bp5\b", re.I)
def prj(c, n, **f): return c.post(f"/powerful/prj/PRJ-{n}", json={"filters": f})
def ok(c, n, **f):
    r = prj(c, n, **f); assert r.status_code == 200, (n, r.text[:200]); return r.json()
def classic(c):
    r = c.get("/reports/v3/construction-vs-plan"); assert r.status_code == 200; return r.json()
