"""UB5 REQ-1389…1392, Q-319, JRN-813/815: the Universal book needs its right AND the P5 right (reports.cash_vs_account.view).
A custom role with only "Customer status" (+ the universal own code) gets 403 on every /api/universal route; Customer
status itself still opens; P5 people keep the book; the Access screen line says it needs the P5 report right."""

import json
import re

import requests

from routers.access_sections import UNI_NOTE
from tests.conftest import BASE, TEST_PASSWORD, session_token
from tests.test_b1_sections import _save, data, tmp_role  # noqa: F401  (fixtures)

API = f"{BASE}/api"
NO_P5 = ["reports.outstanding.view", "reports.universal.view", "reports.outstanding.export"]


def _universal_routes():
    spec = requests.get(f"{API}/openapi.json", timeout=30).json()
    for path, ops in spec["paths"].items():
        if path.startswith("/api/universal"):
            for method in ops:
                yield method.upper(), re.sub(r"\{[^}]+\}", "x", path)


def test_no_p5_person_gets_403_on_every_universal_route_and_customer_status_still_opens(admin_headers, tmp_role):  # noqa: F811
    _save(admin_headers, tmp_role, NO_P5)
    h = {"Authorization": f"Bearer {session_token(tmp_role['email'], TEST_PASSWORD)}"}
    routes, bad = list(_universal_routes()), []
    assert len(routes) >= 10, routes
    for method, path in routes:
        r = requests.request(method, f"{BASE}{path}", json={"filters": {}}, headers=h, timeout=60)
        ok = r.status_code != 200 if path.endswith("/dl") else r.status_code == 403  # /dl: unsigned, nothing served
        if not ok:
            bad.append((method, path, r.status_code))
    assert not bad, bad
    cs = requests.get(f"{API}/reports/v3/customer-status", headers=h, timeout=120)
    assert cs.status_code == 200, cs.text[:300]


def test_p5_person_keeps_the_universal_book(admin_headers, tmp_role):  # noqa: F811
    _save(admin_headers, tmp_role, [*NO_P5, "reports.cash_vs_account.view"])
    h = {"Authorization": f"Bearer {session_token(tmp_role['email'], TEST_PASSWORD)}"}
    for r in (requests.get(f"{API}/universal/meta", headers=h, timeout=60),
              requests.post(f"{API}/universal/run", json={"filters": {}}, headers=h, timeout=180),
              requests.get(f"{API}/universal/meta", headers=admin_headers, timeout=60)):  # fmt: skip
        assert r.status_code == 200, r.text[:300]


def test_access_screen_universal_line_says_it_needs_the_p5_report_right(data):  # noqa: F811
    def walk(ns):
        for n in ns:
            yield n
            yield from walk(n.get("children", []))

    uni = [n for n in walk(data["tree"]) if n["id"] == "reports.universal"]
    assert len(uni) == 1 and uni[0]["also_needs"] == UNI_NOTE[False], uni


def test_access_line_for_another_company_says_cash_never_p5():
    from tests.test_mc2_company import _create, _h

    _, out = _create()
    r = requests.get(f"{API}/access/sections", headers=_h(out["access_token"]), timeout=30)
    assert r.status_code == 200, r.text[:300]

    def walk(ns):
        for n in ns:
            yield n
            yield from walk(n.get("children", []))

    uni = next(n for n in walk(r.json()["tree"]) if n["id"] == "reports.universal")
    print("UB5 non-home universal line:", {k: uni.get(k) for k in ("id", "label", "also_needs")})
    assert uni["also_needs"] == UNI_NOTE[True] and "P5" not in json.dumps(uni), uni
