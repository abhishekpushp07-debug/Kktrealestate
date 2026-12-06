"""Pocket R1: an Owner's role edit is P5-safe at once and survives a restart.
- Removing P5 from a role (the Owner's PATCH) makes the very next FIN / CUS request Account-only; restoring makes it full.
- The startup system-role sync keeps the Owner's removals, still grants defaults the code adds and drops defaults the
  code removes (the old sync reset every system role to the code on every start, which put P5 back)."""

import fcntl
import os
import subprocess
import sys

import requests

from tests.conftest import BASE, TEST_DB, TEST_PASSWORD, session_token
from tests.test_phase_a1a_powerful import _db

API = f"{BASE}/api"
P5 = "reports.cash_vs_account.view"
LOCK = "/tmp/kkt_a1_accounts_role.lock"


def _kkt(db):
    """Other companies have an Accounts role and a roles_version row too: KKT's own."""
    return {"company_id": db.companies.find_one({"company_code": "KK0001"})["id"]}


def _accounts_role(admin_headers):
    roles = requests.get(f"{API}/roles", headers=admin_headers, timeout=30).json()
    return next(r for r in (roles.get("items", roles) if isinstance(roles, dict) else roles) if r["name"] == "Accounts")


def _patch(admin_headers, role, perms):
    r = requests.patch(f"{API}/roles/{role['id']}", json={"permissions": perms, "version": role["version"]},
                       headers=admin_headers, timeout=30)  # fmt: skip
    assert r.status_code == 200, r.text[:300]
    return r.json()


def _ao_flags(h):
    fin = requests.post(f"{API}/powerful/fin/FIN-1", json={"filters": {}}, headers=h, timeout=120).json()
    cus = requests.post(f"{API}/powerful/cus/CUS-5", json={"filters": {}}, headers=h, timeout=120).json()
    return fin["account_only"], cus["account_only"], any("received" in c for c in cus["cancellations"])


def test_removing_p5_from_a_role_reaches_the_very_next_request(admin_headers):
    with open(LOCK, "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        h = {"Authorization": f"Bearer {session_token('accounts@kkt.in', TEST_PASSWORD)}"}
        role = _accounts_role(admin_headers)
        assert P5 in role["permissions"]
        assert _ao_flags(h) == (False, False, True)  # warm the caches with the full view first
        role = _patch(admin_headers, role, [p for p in role["permissions"] if p != P5])
        try:
            assert _ao_flags(h) == (True, True, False)  # no sleep: the very next request
        finally:
            role = _patch(
                admin_headers, _accounts_role(admin_headers), [*_accounts_role(admin_headers)["permissions"], P5]
            )
        assert _ao_flags(h) == (False, False, True)


def _sync():
    """The startup sync in its own process (this worker's motor client may belong to another event loop)."""
    code = "import asyncio; from services.rbac import sync_system_roles; asyncio.run(sync_system_roles())"
    env = {**os.environ, "DB_NAME": TEST_DB}
    r = subprocess.run([sys.executable, "-c", code], check=False, cwd=os.path.join(os.path.dirname(__file__), ".."), env=env,
                       capture_output=True, text=True, timeout=120)  # fmt: skip
    assert r.returncode == 0, r.stderr[-800:]


def test_startup_sync_keeps_the_owners_removal_and_follows_the_code():
    from permissions import SYSTEM_ROLES

    db, want = _db(), SYSTEM_ROLES["Accounts"]["permissions"]
    with open(LOCK, "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        _sync()
        before = db.roles.find_one(
            {"name": "Accounts", **_kkt(db)}, {"_id": 0, "permissions": 1, "defaults_applied": 1}
        )
        new_default = next(p for p in want if p != P5)
        db.roles.update_one({"name": "Accounts", **_kkt(db)}, {
            "$pull": {"permissions": {"$in": [P5, new_default]}, "defaults_applied": new_default},  # code "adds" one
        })  # fmt: skip
        db.roles.update_one(
            {"name": "Accounts", **_kkt(db)},
            {"$push": {"defaults_applied": "x.dropped.view", "permissions": "x.dropped.view"}},
        )  # code "dropped" one
        try:
            _sync()
            after = db.roles.find_one(
                {"name": "Accounts", **_kkt(db)}, {"_id": 0, "permissions": 1, "defaults_applied": 1}
            )
            assert P5 not in after["permissions"]  # the Owner's removal survives the restart
            assert new_default in after["permissions"]  # a default the code added is granted
            assert "x.dropped.view" not in after["permissions"]  # a default the code dropped is taken away
            assert after["defaults_applied"] == want
        finally:
            db.roles.update_one({"name": "Accounts", **_kkt(db)}, {"$set": {"permissions": before["permissions"],
                                                                "defaults_applied": before["defaults_applied"]}})  # fmt: skip
            db.settings.update_one({"key": "roles_version", **_kkt(db)}, {"$inc": {"value": 1}}, upsert=True)


def test_first_sync_adopts_the_db_and_keeps_an_owner_edit():
    """billpe.com's first start on this release: no defaults_applied yet — the Owner's P5 removal must survive it."""
    db = _db()
    with open(LOCK, "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        before = db.roles.find_one(
            {"name": "Accounts", **_kkt(db)}, {"_id": 0, "permissions": 1, "defaults_applied": 1}
        )
        db.roles.update_one(
            {"name": "Accounts", **_kkt(db)}, {"$pull": {"permissions": P5}, "$unset": {"defaults_applied": 1}}
        )
        try:
            _sync()
            after = db.roles.find_one(
                {"name": "Accounts", **_kkt(db)}, {"_id": 0, "permissions": 1, "defaults_applied": 1}
            )
            assert P5 not in after["permissions"]
            assert sorted(after["permissions"]) == sorted(p for p in before["permissions"] if p != P5)
            assert after["defaults_applied"]
        finally:
            db.roles.update_one({"name": "Accounts", **_kkt(db)}, {"$set": {"permissions": before["permissions"],
                                                                "defaults_applied": before["defaults_applied"]}})  # fmt: skip
            db.settings.update_one({"key": "roles_version", **_kkt(db)}, {"$inc": {"value": 1}}, upsert=True)
