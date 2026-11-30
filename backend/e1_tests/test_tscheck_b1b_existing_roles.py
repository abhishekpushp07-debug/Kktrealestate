# ruff: noqa: F403, F405
import json
from _b1b import *
OWN = {v[k] for v in json.load(open("/app/backend/security/report_own_codes.json")).values() for k in ("own_view","own_export") if k in v}
def test_no_own_codes_on_existing_roles():
    c = admin()
    bad = [(r["name"], sorted(set(c.get(f"/roles/{r['id']}").json()["permissions"]) & OWN))
           for r in c.get("/roles", params={"limit": 100}).json()["items"] if not r["name"].lower().startswith("tscheck")]
    bad = [b for b in bad if b[1] and b[0] != "Super Admin"]
    assert not bad, bad
def test_account_only_same_as_shared_rule():
    u = ulogin("accounts.ao@kkt.in"); perms = set(u.get("/auth/me").json()["permissions"])
    assert not perms & OWN
    for k in ("FIN-1", "FIN-3", "PRJ-1"):
        exp = 200 if perms & {"reports.project_statement.view","reports.outstanding.view"} - ({"reports.outstanding.view"} if k.startswith("PRJ") else set()) else 403
        assert pw_run(u, k) == exp, k
    assert classic(u, "customer-status") == (200 if "reports.outstanding.view" in perms else 403)
def test_super_admin_everything():
    c = admin()
    for k in PW: assert pw_run(c, k) == 200, k
    assert universal(c) == 200 and classic(c, "project-statement") == 200 and classic(c, "customer-statement") == 200
