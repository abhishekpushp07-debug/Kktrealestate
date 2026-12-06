# ruff: noqa: F403, F405
from _b1 import *
P5="reports.cash_vs_account.view"
def test_whole_reports_no_p5_then_explicit():
    c=admin(); role,email=make_role_user(c,[], "sp")
    rep=codes_under(node(c,"reports"))
    for bad in [P5,"sales.kyc.reveal","inventory.hold.release_any","inventory.real_status.view"]: assert bad not in rep
    assert save(c,role["id"],rep).status_code==200
    r=save(c,role["id"],rep|{P5}); assert r.status_code==200, r.text
    assert P5 in c.get(f"/roles/{role['id']}").json()["permissions"]
    a=c.get("/audit-logs",params={"entity_id":role["id"],"limit":20}).json()
    assert "role.section_access" in str(a), str(a)[:300]
