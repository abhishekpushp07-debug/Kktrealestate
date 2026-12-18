# ruff: noqa: F403, F405
from _b1b import *
def test_tick_single_grants_own_code_and_audit_once():
    c = admin()
    role, email = make_role_user(c, [], "tick")
    n0 = len(audits(c, role["id"]))
    r = save(c, role["id"], node(c, "reports.powerful.FIN-2")["see"]); assert r.status_code == 200, r.text
    p = c.get(f"/roles/{role['id']}").json()["permissions"]
    assert p == ["reports.fin2.view"], p
    assert len(audits(c, role["id"])) == n0 + 1
    r = save(c, role["id"], p); assert r.status_code == 200 and r.json()["changed"] is False, r.text
    assert len(audits(c, role["id"])) == n0 + 1
    u = ulogin(email); assert pw_run(u, "FIN-2") == 200 and pw_run(u, "FIN-1") == 403
