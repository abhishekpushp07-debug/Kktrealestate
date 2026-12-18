"""MC2-r2: new company's 'Company created' history row, Owner effective access, platform-only 403s."""
import os, json, httpx
import _mc2
from _mc2 import cli, post, BASE

_mc2.CACHE = os.path.join(os.path.dirname(_mc2.__file__), "tscheck_mc2r2_company.json")
PLATFORM_ONLY = {"admin.data.backup", "admin.data.reseed", "admin.demo_refresh.run"}


def owner():
    return _mc2.company()


def kkt_token():
    r = post("/auth/login", {"email": "admin@kkt.in", "password": "Kkt@12345"})
    assert r.status_code == 200, r.text[:200]
    return r.json()["access_token"]


def _created_row(g):
    items = g.get("/history", params={"limit": 100}).json()
    items = items if isinstance(items, list) else items.get("items") or items.get("rows")
    return [i for i in items if i.get("action") == "Company created"][0]


def test_company_created_row_unmasked_list_and_detail():
    c = owner(); g = cli(c["token"])
    row = _created_row(g)
    ch = {x["label"]: x["new"] for x in row["changes"]}
    assert ch.get("Company code") == c["code"], ch
    assert ch.get("Name", "").startswith("tscheck"), ch
    assert ch.get("State") == "Bihar", ch
    d = g.get(f"/history/{row['id']}")
    assert d.status_code == 200, d.text[:200]
    assert c["code"] in d.text and "Bihar" in d.text and "masked" not in d.text
    # Owner shown anywhere in row/detail?
    owner_shown = "Owner" in json.dumps(row) or "tscheck Gamma Owner" in d.text
    print("OWNER_SHOWN", owner_shown, "person", row.get("person", {}).get("name"))
    assert owner_shown, "Owner not present in Company created row: " + json.dumps(row)[:600]


def test_owner_effective_eq_kkt_minus_platform_only():
    c = owner()
    me = cli(c["token"]).get("/auth/me").json()
    kk = cli(kkt_token()).get("/auth/me").json()
    mine, kkt = set(me["permissions"]), set(kk["permissions"])
    assert mine == kkt - PLATFORM_ONLY, (sorted(kkt - PLATFORM_ONLY - mine)[:10], sorted(mine - kkt)[:10])
    assert not (mine & PLATFORM_ONLY)
    for p in ["admin.history.view", "admin.role.view", "admin.access_control.manage", "admin.user.view"]:
        assert p in mine, p


def test_platform_only_endpoints_403():
    c = owner(); g = cli(c["token"])
    calls = [("post", "/admin/start-fresh", {"confirm": "START FRESH"}),
             ("post", "/admin/story-marker", {}),
             ("get", "/admin/backups", None), ("post", "/admin/backup/now", {}),
             ("get", "/admin/scope", None), ("get", "/admin/ops", None)]
    bad = []
    for m, p, b in calls:
        r = g.post(p, json=b) if m == "post" else g.get(p)
        if r.status_code != 403 or "PLATFORM_ONLY" not in r.text:
            bad.append((m, p, r.status_code, r.text[:120]))
    assert not bad, bad
