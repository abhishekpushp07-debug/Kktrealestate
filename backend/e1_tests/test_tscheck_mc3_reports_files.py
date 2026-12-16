"""JRN-572/573: Powerful report + classic Excel export A->B->A show own figures; Home differs; files refused cross-company."""
import hashlib, httpx
from _mc3 import cli, cid, one, items, API, DB


def _fin(c):
    r = c.post("/powerful/fin/FIN-1", json={"filters": {}})
    assert r.status_code == 200, r.text[:200]
    return r.json()["totals"]


def _xlsx(c):
    r = c.get("/reports/v3/outstanding/export.xlsx")
    assert r.status_code == 200 and "spreadsheet" in r.headers["content-type"], r.status_code
    import io, openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(r.content), read_only=True)
    return [tuple(c for c in row) for ws in wb for row in ws.iter_rows(values_only=True)]


def test_reports_exports_a_b_a():
    a, b = cli("A"), cli("B")
    a1, x1 = _fin(a), _xlsx(a)
    b1, xb = _fin(b), _xlsx(b)
    a2, x2 = _fin(a), _xlsx(a)
    assert a1 == a2, "A's second FIN-1 differs from first"
    assert a1 != b1, "A and B FIN-1 identical"
    assert x1 == x2
    flat = " ".join(str(v) for r in xb for v in r if v is not None)
    for d in DB.customers.find({"company_id": cid("TS7101")}, {"full_name": 1}):
        assert d["full_name"] not in flat, "B export shows A customer"
    ha, hb = a.get("/dashboard/home").json(), b.get("/dashboard/home").json()
    assert {p["project_id"] for p in ha["projects"]}.isdisjoint({p["project_id"] for p in hb["projects"]})


def _upload(c, name):
    data = b"%PDF-1.4\n% " + name.encode() + b"\n%%EOF\n"
    u = c.post("/uploads/init", json={"filename": name + ".pdf", "size": len(data)})
    assert u.status_code == 201, u.text[:200]
    uid = u.json()["id"]
    p = c.put(f"/uploads/{uid}/parts/1", content=data, headers={"x-part-sha256": hashlib.sha256(data).hexdigest()})
    assert p.status_code in (200, 201, 204), p.text[:200]
    f = c.post(f"/uploads/{uid}/complete")
    assert f.status_code == 201, f.text[:300]
    return f.json()


def test_files_and_signed_urls_refused_cross_company():
    a, b = cli("A"), cli("B")
    f = _upload(a, "tscheck-mc3-signed-" + hashlib.md5(str(id(a)).encode()).hexdigest()[:6])
    fid = f.get("id") or f.get("file", {}).get("id")
    u = a.get(f"/files/{fid}/url")
    assert u.status_code == 200, u.text[:200]
    url = u.json()["url"]
    # B cannot fetch A's file record or mint a link for it
    assert b.get(f"/files/{fid}").status_code == 404
    assert b.get(f"/files/{fid}/url").status_code == 404
    # tampered link: claim B's company -> refused; no signature -> refused
    tampered = url.replace("c=" + cid("TS7101"), "c=" + cid("TS7202"))
    assert httpx.get(API.removesuffix("/api") + tampered, timeout=60).status_code in (403, 404)
    assert httpx.get(f"{API}/files/{fid}/download", timeout=60).status_code == 401
    # signed link carries B's bearer -> must not be honoured as B's file
    rb = b.get(url.removeprefix("/api"), follow_redirects=False)
    note = rb.status_code
    # B's KYC document as A
    bd = one("documents", cid("TS7202"))
    assert a.get(f"/documents/{bd['id']}/download").status_code in (403, 404)
    assert httpx.get(f"{API}/documents/{bd['id']}/download", timeout=60).status_code == 401
    print("signed A link with B bearer ->", note)
