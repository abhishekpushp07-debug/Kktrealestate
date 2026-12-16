"""R12a regression (BW1/PDF1): Powerful quick export and Universal book download as admin@kkt.in (read-only)."""
import time
from _r12a import kkt

def _wait(c, poll, j, limit=120):
    t0 = time.time()
    while j.get("status") not in ("done", "failed", "error") and time.time() - t0 < limit:
        time.sleep(1.5); j = c.get(poll.format(j["id"])).json()
    assert j.get("status") == "done", j
    return j

def test_powerful_exports():
    c = kkt("admin@kkt.in")
    for code, fmt in (("FIN-1", "pdf"), ("FIN-1", "xlsx")):
        r = c.post(f"/powerful/fin/{code}/export/{fmt}", json={"filters": {}}, timeout=120)
        print(code, fmt, r.status_code, r.headers.get("content-type"), len(r.content))
        assert r.status_code in (200, 202), r.text[:300]
        if r.status_code == 202:
            j = _wait(c, "/powerful/books/{}", r.json())
            r = c.get(f"/powerful/books/{j['id']}/file"); assert r.status_code == 200
        assert len(r.content) > 1000

def test_universal_book_download():
    c = kkt("admin@kkt.in")
    r = c.post("/universal/books", json={"filters": {}, "sections": [], "format": "pdf"}, timeout=120)
    assert r.status_code in (200, 202), r.text[:300]
    j = _wait(c, "/universal/books/{}", r.json())
    f = c.get(f"/universal/books/{j['id']}/file"); print("book", f.status_code, f.headers.get("content-type"), len(f.content))
    assert f.status_code == 200 and f.content[:4] == b"%PDF"
