"""WPF: handler-level company filters (defense in depth under the MC1 guard). TS7101's Owner asks for TS7202's rows on
every WPF route: 404 or none of TS7202's ids. A static check keeps each WPF handler's own filter in place."""

import ast
import inspect
import textwrap

import pytest
import requests

from tests.conftest import BASE, BYPASS_TOKEN

API = f"{BASE}/api"


def _owner(code: str, phone: str) -> dict:
    r = requests.post(f"{API}/auth/staff/login", json={"code": code, "phone": phone, "pin": "582913"},
                      headers={"X-Rate-Limit-Bypass": BYPASS_TOKEN}, timeout=30)  # fmt: skip
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture(scope="module")
def two():
    a, b = _owner("TS7101", "9876571001"), _owner("TS7202", "9876572002")
    get = lambda p, **q: requests.get(f"{API}{p}", params=q, headers=b, timeout=60).json()
    pid = get("/projects")["items"][0]["id"]
    bid = get("/blocks", project_id=pid)["items"][0]["id"]
    fid = get("/flat-cost", project_id=pid)["items"][0]["id"]
    cid = get("/customers")["items"][0]["id"]
    return a, {"project": pid, "block": bid, "flat": fid, "customer": cid}


def test_another_companys_rows_are_404_or_empty_on_every_wpf_route(two):
    a, ids = two
    p, b, f, c = ids["project"], ids["block"], ids["flat"], ids["customer"]
    must_404 = [
        ("post", f"/flat-cost/{f}/price", {"p5": 0}),
        ("get", f"/flat-cost/{f}", None),
        ("put", f"/flat-cost/{f}", {"flat": {"mode": "per_sqft", "rate": 1}}),
        ("get", f"/projects/{p}/summary", None),
        ("get", f"/blocks/{b}/summary", None),
        ("get", f"/customers/{c}/summary", None),
        ("get", f"/customers/{c}/panels", None),
        ("get", f"/projects/{p}/blocks/{b}/payment-plans", None),
    ]
    for m, path, body in must_404:
        r = requests.request(m, f"{API}{path}", json=body, headers=a, timeout=60)
        assert r.status_code == 404, (m, path, r.status_code, r.text[:200])
        assert not any(x in r.text for x in (f, b, c)), (m, path)
    no_rows = [
        f"/flat-cost?project_id={p}",
        f"/customers/{c}/payments",
        f"/projects/{p}/tower-sales",
        f"/inventory/reports/hold-register?project_id={p}",
        f"/inventory/reports/landowner-share?project_id={p}",
        f"/reports/hold-register?project_id={p}",
        f"/reports/landowner-share?project_id={p}",
        "/catalogues",
    ]
    for path in no_rows:
        r = requests.get(f"{API}{path}", headers=a, timeout=60)
        assert r.status_code < 500, (path, r.status_code)
        assert f not in r.text and b not in r.text and c not in r.text, path


def _handlers():
    from routers import (
        bootstrap,
        catalogues,
        construction,
        customers,
        flat_cost,
        inventory,
        propagation,
        reports_n,
        structure,
    )

    return [flat_cost.get_cost, flat_cost.save_cost, flat_cost.price_preview, flat_cost.list_costs,
            bootstrap.project_summary, bootstrap.block_summary, bootstrap.customer_summary, customers.customer_panels,
            customers.customer_payments, structure.tower_sales, construction.block_payment_plans, inventory._flats,
            inventory.report_holds, catalogues.bundle, propagation.propagation_health, reports_n.hold_register]  # fmt: skip


@pytest.mark.parametrize("fn", _handlers(), ids=lambda f: f"{f.__module__}.{f.__name__}")
def test_each_wpf_handler_carries_its_own_company_filter(fn):
    tree = ast.parse(textwrap.dedent(inspect.getsource(fn)))
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "id", None) == "cm"]
    assert calls, f"{fn.__name__}: no company_match(...) of its own (WPF)"
