import json, os, re, uuid, httpx
from conftest import BASE, _pw
from _a2 import login, cus, cdrill, export, pdf_pages, xlsx_cells, walk, P5_RE
MARK = "/app/backend/e1_tests/tscheck_a2_gate_user.json"
def _names(c):
    d = cus(c, "CUS-1"); return {x["customer"] for x in d["customers"]}
def _clean(s, names):
    for n in names: s = s.replace(n, "")
    return s
def test_account_only_leak_scan():
    c = login("accounts.ao@kkt.in"); names = _names(c) | {"Ganesh"}
    bad = []
    for code in ("CUS-1", "CUS-2", "CUS-3", "CUS-4", "CUS-5"):
        d = cus(c, code); assert d["account_only"] is True
        for p, s in walk(d):
            if P5_RE.search(_clean(s, names)): bad.append((code, "json", p, s[:60]))
        pdf = export(c, code, "pdf"); assert pdf.status_code == 200, (code, pdf.status_code)
        for i, t in enumerate(pdf_pages(pdf.content)):
            m = P5_RE.search(_clean(t, names))
            if m: bad.append((code, "pdf", i, t[max(0, m.start()-30):m.end()+30]))
        x = export(c, code, "xlsx"); _, cells = xlsx_cells(x.content)
        for v in cells:
            if P5_RE.search(_clean(v, names)): bad.append((code, "xlsx", v[:60]))
    d1 = cus(c, "CUS-1"); cid = d1["customers"][0]["customer_id"]
    for p, s in walk(cdrill(c, "CUS-1", "customer", cid)):
        if P5_RE.search(_clean(s, names)): bad.append(("CUS-1", "timeline", p, s[:60]))
    assert not bad, bad[:8]
def test_account_only_cus5_shapes():
    d = cus(login("accounts.ao@kkt.in"), "CUS-5")
    assert (d["totals"]["refunds_owed"], d["totals"]["refunds_paid"]) == (94122100, 15513900), d["totals"]
    assert "forfeited" not in d["totals"]
    for x in d["cancellations"]:
        assert not {"deal", "received", "forfeited", "refund_owed", "refund_paid"} & set(x), x
    assert not any("P5" in (w.get("against") or "") for w in d["waivers"])
def _gate_client():
    a = login("admin@kkt.in")
    if os.path.exists(MARK):
        m = json.load(open(MARK))
    else:
        base = [r for r in a.get("/roles").json()["items"] if r["name"] == "Accounts (Account only)"][0] if isinstance(a.get("/roles").json(), dict) else [r for r in a.get("/roles").json() if r["name"] == "Accounts (Account only)"][0]
        perms = [p for p in base["permissions"] if p != "reports.cancellations_refunds.view"]
        sfx = uuid.uuid4().hex[:6]
        r = a.post("/roles", json={"name": f"tscheck-a2-nocanc-{sfx}", "permissions": perms}); assert r.status_code < 300, r.text[:300]
        rid = r.json()["id"]; email = f"tscheck-a2-{sfx}@kkt.in"
        u = a.post("/users", json={"name": f"tscheck a2 {sfx}", "email": email, "password": _pw(), "role_id": rid}); assert u.status_code < 300, u.text[:300]
        m = {"role_id": rid, "user_id": u.json().get("id"), "email": email}; json.dump(m, open(MARK, "w"))
    r = httpx.post(f"{BASE}/auth/login", json={"email": m["email"], "password": _pw()}, timeout=30); assert r.status_code == 200, r.text[:200]
    return httpx.Client(base_url=BASE, headers={"Authorization": "Bearer " + r.json()["access_token"]}, timeout=120), m
def test_cus5_permission_gate():
    c, m = _gate_client()
    meta = c.get("/powerful/meta").json()
    codes = [r["code"] for s in meta["sections"] for r in s["reports"]]
    assert "CUS-5" not in codes and "CUS-1" in codes, codes
    assert c.post("/powerful/cus/CUS-1", json={"filters": {}}).status_code == 200
    assert c.post("/powerful/cus/CUS-5", json={"filters": {}}).status_code == 403
    assert c.post("/powerful/cus/CUS-5/drill", json={"by": "kind", "id": "cancel", "filters": {}}).status_code == 403
    for f in ("pdf", "xlsx"):
        assert c.post(f"/powerful/cus/CUS-5/export/{f}", json={"filters": {}}).status_code == 403
