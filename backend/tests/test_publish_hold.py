"""Publish hold guard: real server starts on scratch databases (preview host + hold, billpe.com + hold, preview no hold)."""

import os
import subprocess
import sys
import time
from pathlib import Path

import pytest
import requests
from dotenv import dotenv_values
from pymongo import MongoClient

BACKEND = Path(__file__).resolve().parents[1]
ENV = dotenv_values(BACKEND / ".env")
MC = MongoClient(ENV["MONGO_URL"])
PREVIEW = "https://flat-ledger-11--18pq6xp9.preview.emergentagent.com"
OWNER = {"email": "owner.hold@billpe-test.in", "password": "Hold#Owner2026x"}
MSG = "Publishing in progress — the preview is paused"


def _start(dbn, host, port):
    env = {**os.environ, **ENV, "DB_NAME": dbn, "ERP_PUBLIC_URL": host, "KKT_STORAGE_GUARD": "1",
           "KKT_JOB_SETTLE_S": "86400", "OWNER_BOOTSTRAP_EMAIL": OWNER["email"],
           "OWNER_BOOTSTRAP_PASSWORD": OWNER["password"]}  # fmt: skip
    with open(f"/tmp/publish_hold_{port}.log", "ab") as log:
        p = subprocess.Popen([sys.executable, "-m", "uvicorn", "server:app", "--host", "127.0.0.1", "--port", str(port)],
                             cwd=BACKEND, env=env, stdout=log, stderr=subprocess.STDOUT)  # fmt: skip
    for _ in range(240):
        try:
            h = requests.get(f"http://127.0.0.1:{port}/api/health", timeout=3)
            if h.status_code == 200 and h.json()["startup"]["done"]:
                return p, h
        except requests.RequestException:
            pass
        time.sleep(0.5)
    p.kill()
    raise AssertionError("server did not finish start-up")


def _stop(p):
    p.terminate()
    p.wait(30)


def _counts(dbn):
    d = MC[dbn]
    return {n: d[n].count_documents({}) for n in d.list_collection_names()}


@pytest.fixture
def scratch():
    names = []

    def make(tag, hold=True):
        n = f"kkt_hold_{tag}"
        MC.drop_database(n)
        if hold:
            MC[n].publish_hold.insert_one({"note": "publish hold", "at": "test"})
        names.append(n)
        return n

    yield make
    for n in names:
        MC.drop_database(n)


def test_preview_hold_writes_nothing_across_three_restarts(scratch):
    dbn = scratch("preview")
    dbs_before = set(MC.list_database_names())
    assert _counts(dbn) == {"publish_hold": 1}
    for _ in range(3):
        p, h = _start(dbn, PREVIEW, 8851)
        try:
            assert h.json()["startup"]["phase"] == "publish_hold"
            time.sleep(3)
            a = "http://127.0.0.1:8851/api"
            for creds in (OWNER, {"email": "admin@kkt.in", "password": "Kkt@12345"}):
                r = requests.post(a + "/auth/login", json=creds, timeout=10)
                assert r.status_code == 503 and r.json()["detail"] == MSG
            assert requests.get(a + "/projects", timeout=10).status_code == 503
            assert requests.get("http://127.0.0.1:8851/health", timeout=10).status_code == 200
            assert _counts(dbn) == {"publish_hold": 1}
        finally:
            _stop(p)
        assert _counts(dbn) == {"publish_hold": 1}
    new = set(MC.list_database_names()) - dbs_before  # other xdist workers may create their own scratch DBs
    assert not [n for n in new if not n.startswith(("kkt_seedtest", "kkt_test", "kkt_simprod", "kkt_hold_"))], new


def test_production_host_drops_hold_and_builds_clean_shell(scratch):
    dbn = scratch("prod")
    MC[dbn].publish_note.insert_one({"note": "old name"})
    p, h = _start(dbn, "https://www.billpe.com", 8852)
    try:
        assert h.json()["startup"]["phase"] != "publish_hold"
        c = _counts(dbn)
        assert "publish_hold" not in c and "publish_note" not in c
        assert c.get("companies") == 1 and c.get("users") == 1 and not c.get("demo_marker")
        assert MC[dbn].roles.count_documents({"system": True}) >= 8 or c.get("roles", 0) >= 8
        assert MC[dbn].users.find_one({})["email"] == OWNER["email"]
        for n in ("projects", "customers", "bookings", "payments"):
            assert not c.get(n)
        b = {"host": "www.billpe.com", "x-forwarded-host": "www.billpe.com"}
        r = requests.post("http://127.0.0.1:8852/api/auth/login", json=OWNER, headers=b, timeout=10)
        assert r.status_code == 200, r.text
    finally:
        _stop(p)


def test_preview_without_hold_demo_seeds_as_today(scratch):
    dbn = scratch("plain", hold=False)
    p, h = _start(dbn, PREVIEW, 8853)
    try:
        assert h.json()["startup"]["phase"] != "publish_hold"
        c = _counts(dbn)
        assert c.get("demo_marker") == 1 and c.get("bookings", 0) > 0 and c.get("projects", 0) > 0
        r = requests.post("http://127.0.0.1:8853/api/auth/login",
                          json={"email": "admin@kkt.in", "password": ENV.get("DEMO_PASSWORD") or "Kkt@12345"},
                          timeout=10)  # fmt: skip
        assert r.status_code != 503
    finally:
        _stop(p)
