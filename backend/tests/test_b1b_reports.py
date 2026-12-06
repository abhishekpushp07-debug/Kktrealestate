"""B1b REQ-907…910, Q-168: per-report own codes. A report opens on its OWN code OR today's shared code, through ONE gate
(services/report_access.may_open); own codes are granted by no system role; unticking one report of a shared family
swaps the shared code for the own codes of the rest."""

import os
import random
import re

import requests

from tests.conftest import BASE, TEST_PASSWORD, session_token
from tests.test_b1_sections import _leaves, _save, data, tmp_role  # noqa: F401  (fixtures)

API = f"{BASE}/api"
HERE = os.path.join(os.path.dirname(__file__), "..")


def test_own_codes_match_the_reports_and_no_role_gets_them():
    from permissions import PERMISSION_SET, SYSTEM_ROLES
    from report_codes import CLASSIC, OWN_CODES, POWERFUL, UNIVERSAL
    from reports_v3.registry import REGISTRY
    from routers import powerful as pw
    from services.report_access import P5, UNIVERSAL_SHARED

    assert [c for c, _n in POWERFUL] == [r["code"] for _k, _n, rs in pw.SECTIONS for r in rs] and len(POWERFUL) == 30
    p5 = {k for k, s in REGISTRY.items() if {s["permission"], s["export_permission"]} & P5}
    assert sorted(k for k, _t in CLASSIC) == sorted(set(REGISTRY) - p5) and p5 == {"cash-vs-account"}
    assert UNIVERSAL in OWN_CODES and UNIVERSAL_SHARED == REGISTRY["customer-status"]["permission"]
    assert OWN_CODES <= PERMISSION_SET and len(OWN_CODES) == 30 + 2 * len(CLASSIC) + 1
    for name, spec in SYSTEM_ROLES.items():
        assert not set(spec["permissions"]) & OWN_CODES, name
    assert not any("cash_vs_account" in c for c in OWN_CODES)


def test_no_report_gate_bypasses_may_open():
    src = {f: open(os.path.join(HERE, "routers", f)).read() for f in ("powerful.py", "reports_v3.py", "universal.py")}
    assert "require(PERM)" not in src["universal.py"] and src["universal.py"].count("Depends(UNI)") >= 10
    assert re.findall(
        r"def _may\(user: dict, code: str\) -> bool:\n    return may_open\(user, code\)", src["powerful.py"]
    )
    assert "_perms(" not in src["powerful.py"].split("def _may")[1]
    v3 = src["reports_v3.py"]
    assert "return may_open(perms, key, spec)" in v3 and v3.count("may_export(user") == 2
    assert not re.search(r'spec\["(export_)?permission"\] in', v3) and 'spec.get("permission_any"' not in v3
    for f in os.listdir(os.path.join(HERE, "routers")):
        if f.endswith(".py") and f not in ("powerful.py", "access_sections.py"):
            assert "powerful_shared" not in open(os.path.join(HERE, "routers", f)).read(), f


def _swap(tree, perms, leaf):
    """The UI's untick (SectionAccess.toggle): drop the leaf's own + shared codes, give the rest of the family theirs."""
    leaves, n = _leaves(tree), set(perms)
    n -= set(leaf["see"])
    for c in [c for c in leaf.get("any", []) if c in n]:
        n.discard(c)
        n |= {x for o in leaves if o is not leaf and c in o.get("any", []) for x in o["see"]}
    return sorted(n)


def test_family_shows_ticked_and_untick_swaps_in_plain_words(admin_headers, data, tmp_role):  # noqa: F811
    leaves = _leaves(data)
    fam = [n for n in leaves if "reports.project_statement.view" in n.get("any", [])]
    assert len(fam) >= 5 and all(n["see"] and n["see"][0].startswith("reports.") for n in fam)
    shared = next(n for n in leaves if n["id"] == "reports.shared.reports.project_statement.view")
    assert shared["see"] == ["reports.project_statement.view"]
    perms = _swap(data, ["reports.project_statement.view"], fam[0])
    assert "reports.project_statement.view" not in perms and fam[0]["see"][0] not in perms
    assert all(n["see"][0] in perms for n in fam[1:])
    _save(admin_headers, tmp_role, ["reports.project_statement.view"])
    ver = requests.get(f"{API}/roles/{tmp_role['id']}", headers=admin_headers).json()["version"]
    r = requests.post(f"{API}/roles/{tmp_role['id']}/sections/summary", json={"permissions": perms, "version": ver},
                      headers=admin_headers)  # fmt: skip
    assert r.status_code == 200, r.text
    note = r.json().get("note") or ""
    assert "reports.project_statement.view" not in note and "own access" in note and "project statement" in note, note


def test_q168_random_report_ticks_api_drill_export_card_headline(admin_headers, data, tmp_role):  # noqa: F811
    rnd = random.Random(168)
    leaves = [n for n in _leaves(data) if n["id"].startswith(("reports.powerful.", "reports.classic."))]
    pw_leaves = [n for n in leaves if n["id"].startswith("reports.powerful.")]
    cl_leaves = [n for n in leaves if n["id"].startswith("reports.classic.") and n["see"]]
    mismatches, checked = [], 0
    for _i in range(10):
        pick = rnd.sample(pw_leaves, 3) + rnd.sample(cl_leaves, 3)
        perms = sorted({c for n in pick for c in n["see"] + (n["change"] if rnd.random() < 0.5 else [])})
        _save(admin_headers, tmp_role, perms)
        h = {"Authorization": f"Bearer {session_token(tmp_role['email'], TEST_PASSWORD)}"}
        mine = {n["id"] for n in pick}
        for n in rnd.sample(pw_leaves, 4) + [x for x in pick if x in pw_leaves]:
            code = n["id"].split(".")[-1]
            sec, want = code[:3].lower(), n["id"] in mine
            run = requests.post(f"{API}/powerful/{sec}/{code}", json={"filters": {}}, headers=h, timeout=120)
            drill = requests.post(f"{API}/powerful/{sec}/{code}/drill", json={"filters": {}, "by": "all"}, headers=h,
                                  timeout=120)  # fmt: skip
            exp = requests.post(f"{API}/powerful/{sec}/{code}/export/xlsx", json={"filters": {}}, headers=h,
                                timeout=180)  # fmt: skip
            checked += 3
            for what, rr in (("run", run), ("drill", drill), ("export", exp)):
                if (rr.status_code != 403) != want:
                    mismatches.append((code, what, rr.status_code, want))
        r = requests.get(f"{API}/powerful/sections", headers=h)
        secs = set(r.json()["sections"]) if r.status_code == 200 else set()
        want_secs = {n["id"].split(".")[-1][:3].lower() for n in pick if n in pw_leaves}
        heads = requests.get(f"{API}/powerful/headlines", headers=h)
        got_heads = set((heads.json().get("cards") or {}).keys()) if heads.status_code == 200 else set()
        want_heads = {n["id"].split(".")[-1] for n in pick if n in pw_leaves}
        checked += 2
        if secs != want_secs:
            mismatches.append(("cards", sorted(secs), sorted(want_secs)))
        if not got_heads <= want_heads:
            mismatches.append(("headlines", sorted(got_heads - want_heads)))
        hub = requests.get(f"{API}/reports/v3", headers=h).json()
        tiles = {t["key"] for s in hub["segments"] for t in s["tiles"]}
        for n in cl_leaves:
            key, want = n["id"].split(".", 2)[2], n["id"] in mine
            checked += 1
            if (key in tiles) != want:
                mismatches.append(("tile", key, want))
        for n in [x for x in pick if x in cl_leaves]:
            key = n["id"].split(".", 2)[2]
            rep = requests.get(f"{API}/reports/v3/{key}?page_size=10", headers=h, timeout=120)
            checked += 1
            if rep.status_code != 200:
                mismatches.append(("open", key, rep.status_code))
            elif rep.json()["meta"].get("can_export") != bool(set(n["change"]) & set(perms)):
                mismatches.append(("can_export", key))
            xl = requests.get(f"{API}/reports/v3/{key}/export.xlsx", headers=h, timeout=180)
            checked += 1
            if (xl.status_code != 403) != bool(set(n["change"]) & set(perms)):
                mismatches.append(("export", key, xl.status_code))
    assert checked > 200 and not mismatches, mismatches[:10]
