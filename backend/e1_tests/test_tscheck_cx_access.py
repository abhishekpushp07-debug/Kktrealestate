import uuid
from _cxbk import B, body, cust, free_flats, kkt, seq, ts7101  # noqa: F401
MSG="Site Reports is not connected yet. Ask the Owner to connect SitePe."
def test_admin_not_connected_and_settings():
    a=kkt("admin@kkt.in")
    me=a.get("/site-reports/me").json(); assert me["allowed"] and me["mode"]=="all"
    r=a.post("/site-reports/open", json={}); assert r.status_code==424 and r.json()["detail"]==MSG, r.text
    for r in (a.get("/site-reports/settings"), a.post("/site-reports/settings/check", json={})):
        j=r.json(); assert r.status_code==200 and j["label"]=="Not connected" and j["address"]=="https://sitepe.app"
        assert "spk_" not in r.text and "key" not in {k.lower() for k in j}
    cat=a.get("/site-reports/catalog").json()["reports"]; names=[x["name"] for x in cat]
    assert len(cat)==15 and any(n.startswith("Universal Book") for n in names), names
def test_roles_section():
    a=kkt("admin@kkt.in"); rs={x["name"]:x["id"] for x in a.get("/roles",params={"page_size":200}).json()["items"]}
    sa=a.get(f"/site-reports/roles/{rs['Super Admin']}").json(); assert sa["mode"]=="all" and sa["locked"]
    for n in ("Accounts","Sales","Employee"): assert a.get(f"/site-reports/roles/{rs[n]}").json()["mode"]=="none"
    cx=a.get(f"/site-reports/roles/{rs['tscheck-cx Accountant']}").json()
    assert cx["mode"]=="some" and sorted(cx["reports"])==["cash-day-book","current-status","site-cost"]
    r=a.post("/roles", json={"name":"tscheck-cx-hist-"+uuid.uuid4().hex[:6],"permissions":[]}); assert r.status_code==201; rid=r.json()["id"]
    try:
        assert a.put(f"/site-reports/roles/{rid}", json={"mode":"some","reports":["site-cost"]}).status_code==200
        h=a.get(f"/audit-logs/entity/role/{rid}").json()["items"]
        row=[x for x in h if x["action"]=="role.site_reports"][0]["changed_fields"][0]
        assert row["old"]["mode"]=="none" and row["new"]["reports"]==["site-cost"]
        a.put(f"/site-reports/roles/{rid}", json={"mode":"none","reports":[]})
    finally: a.delete(f"/roles/{rid}")
def test_no_access_403_and_limited_role():
    for e in ("accounts@kkt.in","sales@kkt.in","employee@kkt.in"):
        c=kkt(e); assert c.get("/site-reports/me").json()["allowed"] is False
        r=c.post("/site-reports/open", json={}); assert r.status_code==403, (e,r.status_code)
    c=kkt("tscheck.cx.accountant@kkt.in"); assert c.get("/site-reports/me").json()["mode"]=="some"
    r=c.post("/site-reports/open", json={}); assert r.status_code==424 and r.json()["detail"]==MSG
    assert c.get("/site-reports/settings").status_code in (403,404)
def test_non_kkt_404():
    c=ts7101()
    for m,p in [("get","/site-reports/me"),("get","/site-reports/settings"),("get","/site-reports/catalog"),("get","/site-reports/roles/x"),("post","/site-reports/open"),("post","/site-reports/settings/check"),("put","/site-reports/roles/x")]:
        r=getattr(c,m)(p, **({"json":{"mode":"none"}} if m!="get" else {})); assert r.status_code==404, (p,r.status_code); assert "spk_" not in r.text
