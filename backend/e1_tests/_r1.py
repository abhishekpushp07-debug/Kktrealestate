import time, io
SGH = "8e4ef80c-0ce8-4fe6-8c46-7b552afe0d8a"; TA = "5d2087ec-b20a-4abb-ae11-3a1bf447f158"
def run(c, filters=None, sections=None):
    r = c.post("/universal/run", json={"filters": filters or {}, "sections": sections or []}); assert r.status_code == 200, r.text; return r.json()
def book(c, body, limit=90):
    t0 = time.time(); r = c.post("/universal/books", json=body); assert r.status_code in (200, 202), r.text
    j = r.json()
    while j["status"] == "running" and time.time()-t0 < limit:
        time.sleep(1); j = c.get(f"/universal/books/{j['id']}").json()
    assert j["status"] == "done", j
    f = c.get(f"/universal/books/{j['id']}/file"); assert f.status_code == 200
    return j, f.content, time.time()-t0
