# ruff: noqa: F403, F405
from _b1b import *
def test_untick_fin3_from_family():
    c = admin(); t = tree(c)
    fam = [n for n in walk(t["tree"]) if "children" not in n and "reports.project_statement.view" in n.get("any", [])]
    assert len(fam) >= 8, [n["id"] for n in fam]
    role, email = make_role_user(c, ["reports.project_statement.view"], "fam")
    perms = sorted({n["see"][0] for n in fam if n["id"] != "reports.powerful.FIN-3"})
    v = c.get(f"/roles/{role['id']}").json()["version"]
    s = c.post(f"/roles/{role['id']}/sections/summary", json={"permissions": perms, "version": v}).json()
    note = s.get("note") or ""
    assert "own access" in note and "FIN-3" in note and "reports.project_statement" not in note, note
    r = save(c, role["id"], perms); assert r.status_code == 200, r.text
    u = ulogin(email)
    open_ = {k: pw_run(u, k) for k in ("FIN-1", "FIN-2", "FIN-4", "FIN-5", "PRJ-1", "PRJ-4")}
    assert set(open_.values()) == {200}, open_
    assert classic(u, "project-statement") == 200
    assert pw_run(u, "FIN-3") == 403
    print("NOTE:", note[:300])
