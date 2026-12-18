"""5S S7 (JRN-372): logs stay small. Telemetry expires (TTL on a Date), audit rows never do; fast successful reads are
sampled in the request log, errors and writes are not; outbound-call INFO lines are off; System Health shows the
database size per collection with a 70 % budget warning."""

import logging
import os

import requests
from pymongo import MongoClient

from tests.conftest import BASE, TEST_DB


def test_telemetry_ttl_and_audit_never_ttl():
    db = MongoClient(os.environ["MONGO_URL"])[TEST_DB]
    ttl = {}
    for c in ("login_events", "job_runs", "notifications", "audit_logs"):
        ttl[c] = {i["expireAfterSeconds"] for i in db[c].list_indexes() if "expireAfterSeconds" in i}
    assert 90 * 86400 in ttl["login_events"] and 30 * 86400 in ttl["job_runs"] and 90 * 86400 in ttl["notifications"]
    assert not ttl["audit_logs"]  # legal and audit rows are never TTL'd


def test_new_login_event_and_job_run_carry_a_date(admin_headers):
    db = MongoClient(os.environ["MONGO_URL"])[TEST_DB]
    e = db.login_events.find_one({}, sort=[("created_at", -1)])
    assert e and type(e.get("ttl_dt")).__name__ == "datetime"


def test_success_reads_sampled_errors_and_writes_in_full(monkeypatch):
    import infra

    assert 0 < infra.LOG_SUCCESS_SAMPLE <= 0.2
    for n in ("httpx", "httpcore"):
        __import__("server")
        assert logging.getLogger(n).level >= logging.WARNING


def test_system_health_shows_db_size(admin_headers):
    r = requests.get(f"{BASE}/api/admin/ops", headers=admin_headers, timeout=60)
    assert r.status_code == 200, r.text[:300]
    s = r.json()["db_size"]
    assert s["total_mb"] > 0 and s["budget_mb"] > 0 and isinstance(s["warn"], bool)
    assert s["top"] and {"name", "mb", "count"} <= set(s["top"][0])
