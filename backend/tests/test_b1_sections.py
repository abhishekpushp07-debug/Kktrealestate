"""B1 section-wise access (REQ-896…906, Q-163…167): one mapping, specials never ticked, byte-identical no-op save,
immediate effect, locks, one audit entry."""

import os
import random
import re

import pytest
import requests
from pymongo import MongoClient

from tests.conftest import BASE, TEST_PASSWORD, session_token

API = f"{BASE}/api"
ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "src")


@pytest.fixture(scope="module")
def mongo():
    return MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]


@pytest.fixture(scope="module")
def data(admin_headers):
    r = requests.get(f"{API}/access/sections", headers=admin_headers, timeout=30)
    assert r.status_code == 200, r.text
    return r.json()


def _walk(nodes):
    for n in nodes:
        yield n
        yield from _walk(n.get("children", []))


def _leaves(d):
    return [n for n in _walk(d["tree"]) if "children" not in n]


def _sat(expr, codes):
    return any(any(c.startswith(a[:-1]) for c in codes) if a.endswith("*") else a in codes for a in expr.split("|"))


def _ui_perms():
    shell = open(os.path.join(ROOT, "components", "layout", "AppShell.jsx")).read()
    app = open(os.path.join(ROOT, "apps", "erp", "ErpApp.jsx")).read()
    nav = re.findall(r'perm: "([^"]+)"', shell)
    routes = re.findall(r'^\s*\["[^"]*", "([^"]+)",', app, re.M) + re.findall(r'perm="([^"]+)"', app)
    return nav, routes


def test_q164_every_nav_route_and_report_is_reachable(data):
    from reports_v3.registry import CONTROL_ROOM, REGISTRY
    from routers import powerful as pw
    from routers.universal import PERM

    reach = {c for n in _leaves(data) for c in n["see"] + n["change"]} | {
        c for s in data["specials"] for c in s["codes"]
    }
    nav, routes = _ui_perms()
    assert len(nav) > 15 and len(routes) > 30
    bad = [p for p in nav + routes if not _sat(p, reach)]
    report_codes = {s["permission"] for s in REGISTRY.values()} | {p for *_x, p in CONTROL_ROOM} | {PERM}
    report_codes |= {c for _k, _n, rs in pw.SECTIONS for r in rs for c in pw._perms(r["code"])}
    bad += sorted(report_codes - reach)
    assert not bad, bad
    ids = [n["id"] for n in _walk(data["tree"])]
    assert len(ids) == len(set(ids))


def test_q166_specials_never_inside_a_tick(data):
    from permissions import LEGACY_EXPANSION, PERMISSION_SET

    special = {c for s in data["specials"] for c in s["codes"]}
    assert {"reports.cash_vs_account.view", "sales.kyc.reveal", "inventory.hold.release_any"} <= special
    assert "inventory.real_status.view" in special
    every_tick = {c for n in _leaves(data) for c in n["see"] + n["change"]}
    assert not every_tick & special
    assert every_tick <= PERMISSION_SET  # no legacy / wildcard code (e.g. report.view ⇒ P5) can be ticked
    assert not every_tick & set(LEGACY_EXPANSION)
    assert not {x for c in every_tick for x in LEGACY_EXPANSION.get(c, [])} & special
    p5_nodes = [n for n in _leaves(data) if n.get("note")]
    assert p5_nodes and all(not n["see"] and not n["change"] for n in p5_nodes)


def test_legacy_wildcard_code_cannot_be_saved(admin_headers, tmp_role):
    r = requests.put(f"{API}/roles/{tmp_role['id']}/sections", json={"permissions": ["report.view"], "version": 1},
                     headers=admin_headers)  # fmt: skip
    assert r.status_code == 422, r.text


def test_q163_open_save_unchanged_is_byte_identical_for_every_role(admin_headers, mongo):
    roles = requests.get(f"{API}/roles?page_size=200", headers=admin_headers).json()["items"]
    assert len(roles) >= 9
    for r in roles:
        before = mongo.roles.find_one({"id": r["id"]})
        res = requests.put(f"{API}/roles/{r['id']}/sections",
                           json={"permissions": list(reversed(r["permissions"])), "version": r.get("version") or 0},
                           headers=admin_headers)  # fmt: skip
        assert res.status_code == 200 and res.json()["changed"] is False, (r["name"], res.text)
        assert mongo.roles.find_one({"id": r["id"]}) == before, r["name"]


@pytest.fixture(scope="module")
def tmp_role(admin_headers):
    name = f"tscheck-b1 q165 {random.randint(1000, 9999)}"
    r = requests.post(f"{API}/roles", json={"name": name, "description": "B1 test", "permissions": []},
                      headers=admin_headers)  # fmt: skip
    assert r.status_code == 201, r.text
    role = r.json()
    email = f"tscheck.b1q{random.randint(10000, 99999)}@kkt.in"
    u = requests.post(f"{API}/users", json={"name": "tscheck B1 Q165", "email": email, "password": TEST_PASSWORD,
                                            "role_id": role["id"]}, headers=admin_headers)  # fmt: skip
    assert u.status_code in (200, 201), u.text
    role["email"] = email
    return role


def _probes():
    from server import app

    out = {}
    for r in app.routes:
        if "GET" not in (getattr(r, "methods", None) or ()) or "{" in r.path or not r.path.startswith("/api/"):
            continue
        if not hasattr(r, "dependant"):
            continue
        perms = set()
        for dep in r.dependant.dependencies:
            if getattr(dep.call, "__name__", "") == "dep" and dep.call.__closure__:
                perms |= {c.cell_contents for c in dep.call.__closure__ if isinstance(c.cell_contents, str)}
        if len(perms) == 1 and "export" not in r.path and "/pdf" not in r.path:
            out.setdefault(perms.pop(), r.path)
    return out


def _save(h, role, perms):
    cur = requests.get(f"{API}/roles/{role['id']}", headers=h).json()
    r = requests.put(f"{API}/roles/{role['id']}/sections", json={"permissions": perms, "version": cur["version"]},
                     headers=h)  # fmt: skip
    assert r.status_code == 200, r.text
    return r.json()


def test_q165_random_tick_sets_take_effect_on_the_next_request(admin_headers, data, tmp_role):
    rnd = random.Random(165)
    leaves = [n for n in _leaves(data) if n["see"]]
    probes = _probes()
    pw_leaves = [n for n in leaves if n["id"].startswith("reports.powerful.")]
    mismatches, checked = [], 0
    for _i in range(10):
        pick = rnd.sample(leaves, 6)
        perms = sorted({c for n in pick for c in n["see"] + (n["change"] if rnd.random() < 0.5 else [])})
        _save(admin_headers, tmp_role, perms)
        h = {"Authorization": f"Bearer {session_token(tmp_role['email'], TEST_PASSWORD)}"}
        me = requests.get(f"{API}/auth/me", headers=h).json()
        if set(me["permissions"]) != set(perms):
            mismatches.append(("me", sorted(set(me["permissions"]) ^ set(perms))))
        for n in rnd.sample(leaves, 12) + pick:
            path = next((probes[c] for c in n["see"] if c in probes), None)
            if not path:
                continue
            want = bool(set(n["see"]) & set(perms))
            got = requests.get(f"{API}{path[4:]}", headers=h, timeout=60).status_code
            checked += 1
            if (got != 403) != want:
                mismatches.append((n["id"], path, got, want))
        for n in rnd.sample(pw_leaves, 5):
            sec, code = n["id"].split(".")[-1].split("-")[0].lower(), n["id"].split(".")[-1]
            got = requests.post(f"{API}/powerful/{sec}/{code}", json={"filters": {}}, headers=h, timeout=120)
            want = bool(set(n["see"] + n.get("any", [])) & set(perms))
            checked += 1
            if (got.status_code == 200) != want:
                mismatches.append((n["id"], got.status_code, want))
        hub = requests.get(f"{API}/reports/v3", headers=h)
        assert hub.status_code == 200, (hub.status_code, perms)
        hub = hub.json()
        r = requests.get(f"{API}/powerful/sections", headers=h)
        secs = set(r.json()["sections"]) if r.status_code == 200 else set()
        for g in next(n for n in _walk(data["tree"]) if n["id"] == "reports.powerful")["children"]:
            want = any(set(x["see"] + x.get("any", [])) & set(perms) for x in g["children"])
            checked += 1
            if (g["id"].split(".")[-1] in secs) != want:
                mismatches.append(("powerful-card", g["id"], want))
        tiles = {t["key"] for s in hub["segments"] for t in s["tiles"]}
        for n in [x for x in leaves if x["id"].startswith("reports.classic.")]:
            want = bool(set(n["see"] + n.get("any", [])) & set(perms))
            key = n["id"].split(".", 2)[2]
            checked += 1
            if (key in tiles) != want:
                mismatches.append(("hub", key, want))
    assert checked > 100 and not mismatches, mismatches[:10]


def test_locks_version_and_permission(admin_headers, data, tmp_role):
    roles = {r["name"]: r for r in requests.get(f"{API}/roles?page_size=200", headers=admin_headers).json()["items"]}
    sa = roles["Super Admin"]
    r = requests.put(f"{API}/roles/{sa['id']}/sections", json={"permissions": sa["permissions"][1:],
                                                                "version": sa["version"]}, headers=admin_headers)  # fmt: skip
    assert r.status_code == 409 and r.json()["code"] == "SYSTEM_ROLE"
    me = requests.get(f"{API}/auth/me", headers=admin_headers).json()
    mine = roles[me["role_name"]] if me.get("role_name") in roles else None
    if mine and mine["name"] != "Super Admin":
        keep = [p for p in mine["permissions"] if p != "admin.role.view"]
        r = requests.put(f"{API}/roles/{mine['id']}/sections", json={"permissions": keep, "version": mine["version"]},
                         headers=admin_headers)  # fmt: skip
        assert r.status_code == 409 and r.json()["code"] == "SELF_ACCESS_CHANGE", r.text
    cur = requests.get(f"{API}/roles/{tmp_role['id']}", headers=admin_headers).json()
    r = requests.put(f"{API}/roles/{tmp_role['id']}/sections",
                     json={"permissions": ["masters.project.view"], "version": cur["version"] - 1},
                     headers=admin_headers)  # fmt: skip
    assert r.status_code == 409 and "Changed by someone" in r.json()["detail"]
    staff = {"Authorization": f"Bearer {session_token('tscheck.b1@kkt.in', TEST_PASSWORD)}"}
    r = requests.put(f"{API}/roles/{tmp_role['id']}/sections",
                     json={"permissions": ["masters.project.view"], "version": cur["version"]}, headers=staff)  # fmt: skip
    assert r.status_code == 403


def test_one_audit_entry_and_summary_in_section_words(admin_headers, data, tmp_role, mongo):
    rec = next(n for n in _leaves(data) if n["id"] == "payments.received")
    _save(admin_headers, tmp_role, [])
    cur = requests.get(f"{API}/roles/{tmp_role['id']}", headers=admin_headers).json()
    want = rec["see"] + ["sales.kyc.reveal"]
    s = requests.post(f"{API}/roles/{tmp_role['id']}/sections/summary", json={"permissions": want,
                                                                           "version": cur["version"]},
                      headers=admin_headers).json()  # fmt: skip
    assert "Payments → Received (See: 2 of 2)" in s["adding"] and "Special power: KYC full number reveal" in s["adding"]
    n0 = mongo.audit_logs.count_documents({"entity_id": tmp_role["id"], "action": "role.section_access"})
    out = _save(admin_headers, tmp_role, want)
    assert out["changed"] is True
    rows = list(mongo.audit_logs.find({"entity_id": tmp_role["id"], "action": "role.section_access"}))
    assert len(rows) == n0 + 1
    assert rows[-1]["before"]["permissions"] == [] and sorted(rows[-1]["after"]["permissions"]) == sorted(want)


def test_seeded_collections_user_jrn490(data):
    h = {"Authorization": f"Bearer {session_token('tscheck.b1@kkt.in', TEST_PASSWORD)}"}
    me = requests.get(f"{API}/auth/me", headers=h).json()
    assert "finance.payment.view" in me["permissions"] and "reports.cash_vs_account.view" not in me["permissions"]
    assert requests.post(f"{API}/powerful/fin/FIN-2", json={"filters": {}}, headers=h, timeout=120).status_code == 200
    assert requests.post(f"{API}/powerful/sal/SAL-1", json={"filters": {}}, headers=h, timeout=120).status_code == 403
    assert requests.get(f"{API}/bookings", headers=h).status_code == 403
