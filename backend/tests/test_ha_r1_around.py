"""HA-r1 (REQ-1317…1320, JRN-774): "around" on sign-in entries holds the clicked entry; a known person's list also has
their changes and sign-ins in the window; an unknown person's list holds only the clicked entry."""

import os
import uuid
from datetime import UTC, datetime, timedelta

import pytest
import requests
from pymongo import MongoClient

from tests.conftest import BASE, TEST_DB, TEST_PASSWORD, session_token

API = f"{BASE}/api"
DB = MongoClient(os.environ["MONGO_URL"])[TEST_DB]


@pytest.fixture(scope="module")
def owner() -> dict:
    return {"Authorization": f"Bearer {session_token('tscheck.b2owner@kkt.in', TEST_PASSWORD)}"}


@pytest.fixture
def rows(owner: dict):
    """Two days ago, 10 s apart: a change, sign-in, sign-out, failed sign-in (known), failed sign-in (Unknown),
    and an audit row with no person. All by / about the owner, in the owner's company."""
    me = requests.get(f"{API}/auth/me", headers=owner).json()
    tpl = DB.audit_logs.find_one({"actor_id": me["id"]}, {"_id": 0}) or pytest.skip("the owner has no History row")
    t = [(datetime.now(UTC) - timedelta(days=2, seconds=-10 * k)).isoformat() for k in range(6)]
    ids = {k: f"har1-{k}-{uuid.uuid4()}" for k in ("change", "in", "out", "failed", "unknown", "nobody")}
    base = {"company_id": me["company_id"], "email": me["email"], "user_id": me["id"], "ip": "10.0.0.1",
            "user_agent": "pytest"}  # fmt: skip
    DB.audit_logs.insert_many([{**tpl, "id": ids["change"], "created_at": t[0]},
                               {**tpl, "id": ids["nobody"], "actor_id": None, "created_at": t[5]}])  # fmt: skip
    DB.login_events.insert_many([
        {**base, "id": ids["in"], "success": True, "reason": "", "created_at": t[1]},
        {**base, "id": ids["out"], "success": True, "reason": "", "event": "sign_out", "created_at": t[2]},
        {**base, "id": ids["failed"], "success": False, "reason": "wrong_password", "created_at": t[3]},
        {**base, "id": ids["unknown"], "user_id": None, "email": "nobody@nowhere.in", "success": False,
         "reason": "invalid_credentials", "created_at": t[4]},
    ])  # fmt: skip
    yield ids
    DB.audit_logs.delete_many({"id": {"$regex": "^har1-"}})
    DB.login_events.delete_many({"id": {"$regex": "^har1-"}})


def _around(owner: dict, rid: str) -> list[str]:
    r = requests.get(f"{API}/history/{rid}/around", headers=owner)
    assert r.status_code == 200, r.text
    return [x["id"] for x in r.json()["items"]]


@pytest.mark.parametrize("clicked", ["in", "out", "failed"])
def test_a_known_person_s_sign_in_entry_shows_itself_their_changes_and_sign_ins(owner, rows, clicked):
    got = _around(owner, rows[clicked])
    assert rows[clicked] in got, "the clicked sign-in entry is missing from its own around list"
    assert {rows["change"], rows["in"], rows["out"], rows["failed"]} <= set(got)
    assert rows["unknown"] not in got and rows["nobody"] not in got


def test_a_change_entry_also_shows_that_person_s_sign_ins(owner, rows):
    got = _around(owner, rows["change"])
    assert {rows["change"], rows["in"], rows["out"], rows["failed"]} <= set(got)
    assert rows["unknown"] not in got and rows["nobody"] not in got


def test_an_unknown_person_s_failed_sign_in_shows_only_itself(owner, rows):
    assert _around(owner, rows["unknown"]) == [rows["unknown"]]
