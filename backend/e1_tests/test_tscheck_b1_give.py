# ruff: noqa: F403, F405
from _b1 import *
def test_give_receipts_fin2():
    c=admin()
    role,email=make_role_user(c,[], "give")
    perms=codes_under(node(c,"payments.received"))|set(node(c,"reports.powerful.FIN-2")["see"])
    s=c.post(f"/roles/{role['id']}/sections/summary", json={"permissions":sorted(perms),"version":role["version"]}).json()
    assert s["changed"] and "adding" in str(s).lower() or s.get("added"), s
    r=save(c,role["id"],perms); assert r.status_code==200 and r.json()["changed"], r.text
    u=ulogin(email)
    assert u.get("/payments",params={"limit":1}).status_code==200
    assert u.get("/bookings",params={"limit":1}).status_code==403
    me=u.get("/auth/me").json(); assert "reports.cash_vs_account.view" not in str(me.get("permissions",""))
    assert u.get("/powerful/sections").status_code==200
