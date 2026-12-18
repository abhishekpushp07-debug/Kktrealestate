"""HA (REQ-1313…1316, JRN-771): History "around" is centred on the clicked change and always includes it."""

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


def _burst(owner: dict, n: int) -> list[str]:
    """n changes by the owner within 30 minutes, three days ago (copies of one of their own rows)."""
    me = requests.get(f"{API}/auth/me", headers=owner).json()["id"]
    tpl = DB.audit_logs.find_one({"actor_id": me}, {"_id": 0}) or pytest.skip("the owner has no History row to copy")
    t0 = datetime.now(UTC) - timedelta(days=3)
    rows = [
        {**tpl, "id": f"ha-{uuid.uuid4()}", "created_at": (t0 + timedelta(seconds=4 * k)).isoformat()} for k in range(n)
    ]
    DB.audit_logs.insert_many([dict(r) for r in rows])
    return [r["id"] for r in rows]


@pytest.fixture
def cleanup():
    yield
    DB.audit_logs.delete_many({"id": {"$regex": "^ha-"}})


def test_a_busy_person_s_around_list_holds_the_clicked_change_and_its_neighbours(owner, cleanup):
    ids = _burst(owner, 400)
    near = requests.get(f"{API}/history/{ids[350]}/around", headers=owner).json()["items"]
    got = [x["id"] for x in near]
    assert ids[350] in got, "the clicked change is missing from its own around list"
    assert set(ids[200:351]) <= set(got) and set(ids[351:400]) <= set(got)
    assert len(got) <= 301 and [x["at"] for x in near] == sorted(x["at"] for x in near)


def test_up_to_300_changes_the_list_is_the_whole_window(owner, cleanup):
    ids = _burst(owner, 300)
    got = [x["id"] for x in requests.get(f"{API}/history/{ids[0]}/around", headers=owner).json()["items"]]
    assert [i for i in got if i.startswith("ha-")] == ids
