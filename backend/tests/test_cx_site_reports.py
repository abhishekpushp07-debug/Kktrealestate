"""Phase CX (REQ-1090…1122): the Site Reports button against the SitePe stand-in (tests/lab/sitepe_standin.py, started by
conftest with a session-only key). The product never fakes a SitePe answer; only this suite and the lab talk to the stand-in."""

import asyncio
import uuid

import requests
from pymongo import MongoClient

from tests.conftest import BASE, BYPASS_TOKEN, SITEPE_STANDIN, TEST_DB, TEST_PASSWORD, session_token

API = f"{BASE}/api"


def _h(mail="admin@kkt.in"):
    return {"Authorization": f"Bearer {session_token(mail, TEST_PASSWORD)}", "X-Rate-Limit-Bypass": BYPASS_TOKEN}


def _opens():
    return [
        c for c in requests.get(f"{SITEPE_STANDIN}/lab/calls", timeout=10).json()["calls"] if c["path"] == "open-link"
    ]


def _db():
    import os

    return MongoClient(os.environ["MONGO_URL"])[TEST_DB]


def _role(name):
    return next(
        r
        for r in requests.get(f"{API}/roles", params={"page_size": 200}, headers=_h(), timeout=30).json()["items"]
        if r["name"] == name
    )


def test_super_admin_press_sends_name_and_role_only_and_keeps_no_link():
    requests.post(f"{SITEPE_STANDIN}/lab/reset", timeout=10)
    key = str(uuid.uuid4())
    r = requests.post(f"{API}/site-reports/open", headers={**_h(), "Idempotency-Key": key}, timeout=30)
    assert r.status_code == 200, r.text[:300]
    url = r.json()["site_reports_url"]
    assert url.startswith(SITEPE_STANDIN + "/api/client-portal/app?c=") and r.headers["cache-control"] == "no-store"
    assert set(_opens()[-1]["body"]) == {
        "staff_name",
        "role",
    }  # REQ-1096/1097: All → no reports field, no phone / e-mail
    db = _db()
    claim = db.idempotency_claims.find_one({"key": key}, {"_id": 0, "body": 1, "secret_redacted": 1})
    assert claim and claim["body"] == "" and claim["secret_redacted"]  # REQ-1095: the replay store never keeps the link
    code = url.split("c=")[1]
    assert not db.audit_logs.find_one({"$or": [{"after.result": {"$regex": code}}, {"after.title": {"$regex": "c="}}]})
    row = db.audit_logs.find_one({"action": "site_reports.open"}, sort=[("created_at", -1)])
    assert row["after"]["title"] == "Site Reports opened" and row["after"]["reports_sent"] == "All reports"


def test_no_access_is_403_and_sitepe_is_not_called():
    n = len(_opens())
    r = requests.post(f"{API}/site-reports/open", headers=_h("employee@kkt.in"), timeout=30)
    assert r.status_code == 403 and len(_opens()) == n
    assert requests.get(f"{API}/site-reports/me", headers=_h("employee@kkt.in"), timeout=30).json()["allowed"] is False


def test_single_reports_send_exactly_the_role_list_and_survive_the_baseline_sync():
    role = _role("Accounts")
    r = requests.put(f"{API}/site-reports/roles/{role['id']}", json={"mode": "some", "reports": ["site-cost", "current-status"]},
                     headers=_h(), timeout=30)  # fmt: skip
    assert r.status_code == 200, r.text[:300]
    try:
        r = requests.post(f"{API}/site-reports/open", headers=_h("accounts@kkt.in"), timeout=30)
        assert r.status_code == 200, r.text[:300]
        assert _opens()[-1]["body"]["reports"] == ["current-status", "site-cost"]
        assert _opens()[-1]["body"]["role"] == "Accounts"
        from core import company_scope as cs
        from services.rbac import sync_system_roles

        async def sync():
            with cs.platform("test: RBAC baseline sync"):
                return await sync_system_roles()

        asyncio.run(sync())  # REQ-1104: the sync only touches permissions
        assert _db().roles.find_one({"id": role["id"]})["site_reports"] == {
            "mode": "some",
            "reports": ["current-status", "site-cost"],
        }
        hist = _db().audit_logs.find_one(
            {"action": "role.site_reports", "entity_id": role["id"]}, sort=[("created_at", -1)]
        )
        assert hist["before"]["site_reports"]["mode"] == "none" and hist["after"]["site_reports"]["mode"] == "some"
    finally:
        requests.put(f"{API}/site-reports/roles/{role['id']}", json={"mode": "none"}, headers=_h(), timeout=30)


def test_super_admin_role_is_locked_to_all():
    r = requests.put(
        f"{API}/site-reports/roles/{_role('Super Admin')['id']}", json={"mode": "none"}, headers=_h(), timeout=30
    )
    assert r.status_code == 409


def test_each_sitepe_refusal_shows_the_exact_english():
    want = {"revoked": "SitePe did not accept BillPe's key. Ask the Owner for a new key.",
            "closed": "SitePe has closed Site Reports for now.", "no_site": "SitePe has no site for KKT yet.",
            "no_report": "None of your Site Reports is turned on at SitePe yet. Ask the Owner.",
            "bad_list": "Site Reports setup needs a fix. Ask the Owner.", "busy": "Too many opens this minute. Please try again in a minute.",
            "error": "SitePe is not answering. Please try again later."}  # fmt: skip
    try:
        for answer, text in want.items():
            requests.post(f"{SITEPE_STANDIN}/lab/set", json={"answer": answer}, timeout=10)
            r = requests.post(f"{API}/site-reports/open", headers=_h(), timeout=30)
            assert r.status_code == (429 if answer == "busy" else 424) and r.json()["detail"] == text, (
                answer,
                r.text[:200],
            )
    finally:
        requests.post(f"{SITEPE_STANDIN}/lab/reset", timeout=10)


def test_check_connection_stores_only_the_catalog_metadata():
    r = requests.post(f"{API}/site-reports/settings/check", headers=_h(), timeout=30)
    assert r.status_code == 200 and r.json()["label"] == "Connected" and r.json()["address"] == SITEPE_STANDIN
    doc = _db().settings.find_one({"key": "site_reports_sitepe"}, {"_id": 0})
    assert {k for row in doc["catalog"] for k in row} == {
        "id",
        "name",
        "group",
        "on",
    }  # REQ-1120: no "about", no figures


def test_other_company_gets_404_on_every_site_reports_route():
    r = requests.post(f"{API}/auth/staff/login", json={"code": "TS7101", "phone": "9876571001", "pin": "582913"},
                      headers={"X-Rate-Limit-Bypass": BYPASS_TOKEN}, timeout=30)  # fmt: skip
    h = {"Authorization": f"Bearer {r.json()['access_token']}"}
    rid = _role("Accounts")["id"]
    n = len(requests.get(f"{SITEPE_STANDIN}/lab/calls", timeout=10).json()["calls"])
    for method, path in (("GET", "/me"), ("POST", "/open"), ("GET", "/settings"), ("POST", "/settings/check"), ("GET", "/catalog"),
                         ("GET", f"/roles/{rid}"), ("PUT", f"/roles/{rid}")):  # fmt: skip
        r = requests.request(
            method,
            f"{API}/site-reports{path}",
            headers=h,
            json={"mode": "all"} if method == "PUT" else None,
            timeout=30,
        )
        assert r.status_code == 404, (method, path, r.status_code)
    assert len(requests.get(f"{SITEPE_STANDIN}/lab/calls", timeout=10).json()["calls"]) == n
