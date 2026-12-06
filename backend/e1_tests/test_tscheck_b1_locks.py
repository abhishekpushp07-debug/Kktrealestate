# ruff: noqa: F403, F405
from _b1 import *
def roles(c): return {r["name"]:r for r in c.get("/roles",params={"limit":100}).json()["items"]}
def test_locks():
    c=admin(); R=roles(c); sa=R["Super Admin"]
    x=c.put(f"/roles/{sa['id']}/sections", json={"permissions":sa["permissions"][:-1],"version":sa["version"]}); assert x.status_code==409, x.text
    me=c.get("/auth/me").json(); mine=me.get("role_id") or (me.get("role_ids") or [None])[0]
    role,_=make_role_user(c,["finance.payment.view"],"lk")
    st=c.put(f"/roles/{role['id']}/sections", json={"permissions":["finance.payment.view","finance.ledger.view"],"version":role["version"]+5})
    assert st.status_code==409 and "reload" in st.text, st.text
    lg=save(c,role["id"],["finance.payment.view","report.view"]); assert lg.status_code==422, lg.text
    wc=save(c,role["id"],["finance.payment.view","*"]); assert wc.status_code==422, wc.text
def test_self_access_admin_role():
    # create a role-manager user on own tscheck role, then try to strip own roles access
    c=admin()
    role,email=make_role_user(c,["admin.role.view","admin.role.edit","admin.user.view"],"self")
    u=ulogin(email)
    r=save(u,role["id"],["admin.user.view"]); assert r.status_code==409 and "SELF" in r.text, r.text
