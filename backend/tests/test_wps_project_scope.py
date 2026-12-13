"""WPS: three website routes checked the company but not the person's project scope. A one-project person asking for
another project's flat card, inventory counters or cost breakdown now gets 404 (the website's convention for an
out-of-scope project: ensure_project_access → 404 "Project not found"); their own project still answers 200."""

import os
import uuid

import pytest
import requests

from permissions import ALL_PERMISSIONS
from tests.conftest import BASE, session_token


def _db():
    from pymongo import MongoClient

    return MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]


@pytest.fixture(scope="module")
def one_project(admin_headers):
    db = _db()
    company = requests.get(f"{BASE}/api/auth/me", headers=admin_headers, timeout=30).json()["company_id"]
    flats = {}
    for f in db.flats.find({"company_id": company, "is_active": True, "cost_ready": True}, {"id": 1, "project_id": 1}):
        flats.setdefault(f["project_id"], f["id"])
        if len(flats) == 2:
            break
    assert len(flats) == 2, "needs two projects with a priced flat"
    (mine, my_flat), (other, other_flat) = flats.items()
    role_id = f"role-wps-{uuid.uuid4()}"
    db.roles.insert_one({"id": role_id, "company_id": company, "name": f"WPS {role_id[-4:]}", "is_system": False,
                         "is_active": True, "version": 1,
                         "permissions": list(ALL_PERMISSIONS)})  # fmt: skip  # every right: no 403 hides a route
    email = f"wps-{uuid.uuid4().hex[:8]}@kkt.in"
    r = requests.post(f"{BASE}/api/users", headers=admin_headers, timeout=30,
                      json={"name": "WPS Scoped", "email": email, "phone": f"94{uuid.uuid4().int % 10**8:08d}",
                            "role_id": role_id, "project_scope": [mine], "password": "Scoped@12345"})  # fmt: skip
    assert r.status_code == 201, r.text
    uid = r.json()["id"]
    db.users.update_one({"id": uid}, {"$set": {"must_change_password": False}})
    h = {"Authorization": f"Bearer {session_token(email, 'Scoped@12345')}"}
    yield {"h": h, "mine": (mine, my_flat), "other": (other, other_flat)}
    db.users.delete_one({"id": uid})
    db.roles.delete_one({"id": role_id})


def _three(h, project, flat):
    card = requests.get(f"{BASE}/api/inventory/flat-card/{flat}", headers=h, timeout=30)
    summary = requests.get(f"{BASE}/api/inventory/summary", params={"project_id": project}, headers=h, timeout=30)
    bd = requests.post(f"{BASE}/api/bookings/breakdown-preview", json={"flat_id": flat, "agreement_value": 1000000},
                       headers=h, timeout=30)  # fmt: skip
    return card, summary, bd


def test_another_projects_card_counters_and_breakdown_are_404(one_project):
    for r in _three(one_project["h"], *one_project["other"]):
        assert r.status_code == 404 and r.json()["code"] == "NOT_FOUND", (r.request.url, r.status_code, r.text[:200])


def test_the_persons_own_project_still_answers(one_project):
    for r in _three(one_project["h"], *one_project["mine"]):
        assert r.status_code == 200, (r.request.url, r.status_code, r.text[:200])


def test_full_scope_people_see_every_project(admin_headers, one_project):
    for p, f in (one_project["mine"], one_project["other"]):
        assert [r.status_code for r in _three(admin_headers, p, f)] == [200, 200, 200]


BY_PROJECT = ["/api/payments/demands", "/api/refunds", "/api/site-visits", "/api/site-visits/export",
              "/api/inventory/reports/hold-register", "/api/inventory/reports/landowner-share", "/api/reports/hold-register",
              "/api/reports/landowner-share", "/api/reports/inventory-control", "/api/reports/masked-inventory",
              "/api/bookings/agreement-desk/list", "/api/payment-plan-assignments", "/api/demands/register", "/api/demands/kpis",
              "/api/leads", "/api/leads/board", "/api/stage-plans", "/api/payment-plans/structured", "/api/reports/service-sla",
              "/api/reports/construction-progress", "/api/reports/site-visits", "/api/reports/construction-vs-plan",
              "/api/reports/discount-register"]  # fmt: skip


@pytest.fixture(scope="module")
def broad(one_project):
    return one_project


@pytest.mark.parametrize("path", BY_PROJECT)
def test_every_wps_route_refuses_another_projects_id(broad, path):
    h, (other, _f) = broad["h"], broad["other"]
    r = requests.get(f"{BASE}{path}", params={"project_id": other}, headers=h, timeout=60)
    assert r.status_code == 404 and r.json()["code"] == "NOT_FOUND", (path, r.status_code, r.text[:200])
    mine = requests.get(f"{BASE}{path}", params={"project_id": broad["mine"][0]}, headers=h, timeout=60)
    assert mine.status_code == 200, (path, mine.status_code, mine.text[:200])


def test_block_payment_plans_refuse_another_project(broad):
    db = _db()
    other = broad["other"][0]
    b = db.blocks.find_one({"project_id": other, "is_active": True}, {"id": 1})
    r = requests.get(f"{BASE}/api/projects/{other}/blocks/{b['id']}/payment-plans", headers=broad["h"], timeout=30)
    assert r.status_code == 404
