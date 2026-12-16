# ruff: noqa: F403, F405
from _b1 import *
def test_remove_and_advanced_kept():
    c=admin(); rec=codes_under(node(c,"payments.received"))
    adv=[x for x in tree(c)["advanced_only"]]; adv=[x if isinstance(x,str) else x["code"] for x in adv]
    extra=next(x for x in adv if "cash_vs_account" not in x and not x.startswith("admin."))
    role,email=make_role_user(c, rec|{extra}, "rm")
    u=ulogin(email); assert u.get("/payments",params={"limit":1}).status_code==200
    r=save(c,role["id"],{extra}); assert r.status_code==200, r.text
    assert u.get("/payments",params={"limit":1}).status_code==403
    assert c.get(f"/roles/{role['id']}").json()["permissions"]==[extra]
