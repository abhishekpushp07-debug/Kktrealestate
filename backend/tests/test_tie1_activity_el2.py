"""TIE1 (JRN-1236): the Activity report a non-Owner reads leaves out EL history (EL2); the Owner's counts it. The
report tie-out depends on exactly this split, so it is pinned here."""

import os
import uuid
from datetime import datetime, timezone

import requests
from pymongo import MongoClient

from tests.conftest import BASE, TEST_DB, TEST_PASSWORD, session_token

API = f"{BASE}/api"
DB = MongoClient(os.environ["MONGO_URL"])[TEST_DB]
DAY = "2020-01-02"


def _count(tok, action):
    r = requests.get(
        f"{API}/reports/activity",
        params={"from_date": DAY, "to_date": DAY},
        headers={"Authorization": f"Bearer {tok}"},
        timeout=60,
    )
    assert r.status_code == 200, r.text
    return sum(a["count"] for a in r.json()["actions"] if a.get("action") == action)


def test_activity_hides_el_history_from_a_non_owner_only():
    cid = DB.users.find_one({"email": "admin@kkt.in"})["company_id"]
    rows = [
        {
            "id": str(uuid.uuid4()),
            "company_id": cid,
            "action": act,
            "entity_type": "tie1",
            "created_at": datetime(2020, 1, 2, 6, tzinfo=timezone.utc).isoformat(),
        }
        for act in ("el.tie1_probe", "tie1.probe")
    ]
    DB.audit_logs.insert_many(rows)
    try:
        admin = session_token("admin@kkt.in", TEST_PASSWORD)
        owner = session_token(
            os.environ["OWNER_BOOTSTRAP_EMAIL"].strip().lower(), os.environ["OWNER_BOOTSTRAP_PASSWORD"]
        )
        assert _count(admin, "tie1.probe") == 1
        assert _count(admin, "el.tie1_probe") == 0
        assert _count(owner, "el.tie1_probe") == 1
    finally:
        DB.audit_logs.delete_many({"id": {"$in": [r["id"] for r in rows]}})
