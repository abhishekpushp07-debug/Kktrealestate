"""5S S4 nightly heal: a corrupted summary is rebuilt from source by the nightly step, audited with before/after, and
shown on System Health. If source and ledger lines disagree, nothing is written and the booking stays flagged."""

import json
import os
import subprocess
import sys
import time
from datetime import UTC, datetime, timedelta, timezone

import pytest
import requests
from pymongo import MongoClient

from tests.conftest import BASE, TEST_DB

pytestmark = pytest.mark.load_sensitive  # the nightly step scans every booking
HERE = os.path.join(os.path.dirname(__file__), "..")
NIGHTLY = (
    "import asyncio, json, sys\nsys.path.insert(0, '.')\nfrom services import integrity_heal\n"
    "ir = asyncio.run(integrity_heal.nightly())\nprint(json.dumps({'ok': ir['ok']}))"
)


def _nightly():
    env = {**os.environ, "DB_NAME": TEST_DB}
    out = subprocess.run(
        [sys.executable, "-c", NIGHTLY], cwd=HERE, capture_output=True, text=True, timeout=280, env=env
    )
    assert out.returncode == 0, out.stderr[-2000:]


def _db():
    return MongoClient(os.environ["MONGO_URL"])[TEST_DB]  # never the preview DB


IST = timezone(timedelta(hours=5, minutes=30))
QUIET_JOBS = ("DAILY_DUES", "NIGHTLY_INTEGRITY")


def _since_0030_ist() -> str:
    """The scheduler's own night boundary (server._dues_loop): the last 00:30 IST."""
    now = datetime.now(IST)
    since = now.replace(hour=0, minute=30, second=0, microsecond=0)
    return (since - timedelta(days=1) if since > now else since).astimezone(UTC).isoformat()


@pytest.fixture(scope="module", autouse=True)
def _backend_quiet() -> None:
    """TO: these tests run their own nightly, then read the work booking's ledger_rev and heal row, so the private test
    backend must not do that work at the same moment. On a fresh lab copy it does: the start-up step `reconcile`
    rebuilds every booking, and ~25 s after it takes the scheduler lease its catch-up runs DAILY_DUES +
    NIGHTLY_INTEGRITY over every company. Wait until start-up is done and tonight's runs are finished."""
    db = _db()
    for _ in range(180):
        startup = requests.get(f"{BASE}/api/health", timeout=30).json().get("startup") or {}
        runs = list(db.job_runs.find({"started_at": {"$gte": _since_0030_ist()}}, {"_id": 0, "job": 1, "status": 1}))
        ok = {r["job"] for r in runs if r["status"] == "OK"}
        if startup.get("done") and all(r["status"] != "RUNNING" for r in runs) and ok >= set(QUIET_JOBS):
            return
        time.sleep(1)
    pytest.fail(f"the test backend never went quiet: startup {startup}, tonight's runs {runs}")


def test_corrupted_summary_is_healed_audited_and_shown(work_booking, admin_headers):
    db = _db()
    bid = work_booking["id"]
    good = db.bookings.find_one({"id": bid})["summary"]
    db.bookings.update_one({"id": bid}, {"$inc": {"summary.paid_paise": 12345, "summary.cash_paid_paise": 12345}})
    _nightly()
    healed = db.bookings.find_one({"id": bid})["summary"]
    assert healed["paid_paise"] == good["paid_paise"] and healed["cash_paid_paise"] == good["cash_paid_paise"]
    a = db.audit_logs.find_one({"action": "integrity.heal", "entity_id": bid}, sort=[("created_at", -1)])
    assert (
        a and a["before"]["paid_paise"] == good["paid_paise"] + 12345 and a["after"]["paid_paise"] == good["paid_paise"]
    )
    r = requests.get(f"{BASE}/api/admin/integrity-report", headers=admin_headers, timeout=60).json()
    assert bid in [h["booking_id"] for h in r["last_heal"]["healed"]], r["last_heal"]


def test_heal_writes_nothing_when_ledger_lines_disagree(work_booking):
    db = _db()
    bid = work_booking["id"]
    last = db.ledger_entries.find_one({"booking_id": bid}, sort=[("seq", -1)])
    db.ledger_entries.update_one({"_id": last["_id"]}, {"$inc": {"outstanding_paise": 777}})  # a stale ledger line
    try:
        before = db.bookings.find_one({"id": bid})
        _nightly()
        after = db.bookings.find_one({"id": bid})
        assert after["summary"] == before["summary"] and after.get("ledger_rev") == before.get("ledger_rev")
        assert db.ledger_entries.find_one({"_id": last["_id"]})["outstanding_paise"] == last["outstanding_paise"] + 777
        co = db.bookings.find_one({"id": bid}, {"company_id": 1})["company_id"]
        # TO: the row is per company; unscoped, find_one follows the (key, company_id) index and may read another company's
        heal = db.settings.find_one({"key": "integrity_last_heal", "company_id": co})["value"]
        bad = [h for h in heal["unhealed"] if h["booking_id"] == bid]
        assert bad and "ledger lines" in bad[0]["why"], json.dumps(heal)[:500]
    finally:
        db.ledger_entries.update_one({"_id": last["_id"]}, {"$set": {"outstanding_paise": last["outstanding_paise"]}})
