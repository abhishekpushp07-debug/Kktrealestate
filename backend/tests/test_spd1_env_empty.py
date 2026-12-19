"""SPD1 F3 (REQ-1785, JRN-1156/1157): a numeric env key set to an EMPTY value behaves exactly like an unset one (the
documented default); a non-number such as "abc" still stops the start, as in 12.2.2."""

import json
import os
import subprocess
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
KEYS = ["ACCESS_TOKEN_MINUTES", "API_LOOP_LAG_SHED_S", "API_MAX_INFLIGHT", "EXPORT_SYNC_MAX", "INDEX_BUDGET_S", "KKT_BG_DUTY",
        "KKT_GC_EVERY_S", "KKT_GC_THRESHOLD", "KKT_JOB_DUTY", "KKT_JOB_SETTLE_S", "KKT_LEASE_TTL", "KKT_TRACEMALLOC_DEPTH",
        "MC1_STAMP_SETTLE_S", "MC1_SWEEP_S", "MONGO_CONNECT_MS", "MONGO_MAX_POOL", "MONGO_MIN_POOL", "MONGO_SOCKET_MS",
        "MONGO_SST_MS", "MONGO_WAIT_QUEUE_MS", "QUERY_BUDGET_REPORT_MS", "QUERY_BUDGET_SEARCH_MS", "REDIS_DAILY_COMMANDS",
        "REDIS_MAX_VALUE_BYTES", "REDIS_SHARE_MAX_BYTES", "REDIS_SHARE_MIN_MS", "REDIS_TIMEOUT_MS", "REFRESH_TOKEN_DAYS",
        "REPORT_VIEW_MAX", "REQUEST_TIMEOUT_S", "TRUSTED_PROXY_HOPS", "TTLCACHE_MAX", "TTLCACHE_MAX_MB", "WEB_CONCURRENCY", "BCRYPT_THREADS"]  # fmt: skip

PROBE = """
import json, server, deps, db, infra, storage, core.client_ip as ip, routers.auth as au, routers.exports as ex
from services import budgets, cache, company_stamp, duty, job_runs, leader, loadshed, ttlcache
print(json.dumps({"access": deps.ACCESS_MINUTES, "refresh": au.REFRESH_DAYS, "pool": db.POOL, "timeout": infra.REQUEST_TIMEOUT_S,
  "budget": storage.REQUEST_BUDGET_S, "hops": ip.TRUSTED_PROXY_HOPS, "export": ex.EXPORT_SYNC_MAX,
  "budgets": [budgets.SEARCH_MS, budgets.REPORT_MS], "cache": [cache.TIMEOUT, cache.MAX_VALUE, cache.DAILY_CAP],
  "stamp": [company_stamp.SETTLE_S, company_stamp.SWEEP_S], "duty": [duty.DUTY, job_runs.JOB_DUTY], "lease": leader.TTL,
  "shed": [loadshed.MAX_INFLIGHT, loadshed.LAG_THRESHOLD_S], "ttl": [ttlcache.MAX_ENTRIES, ttlcache.MAX_BYTES,
  ttlcache.SLOW_S, ttlcache.SHARE_MAX]}))
"""


def _run(over: dict) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k not in KEYS} | over
    return subprocess.run(
        [sys.executable, "-c", PROBE], cwd=BACKEND, env=env, capture_output=True, text=True, timeout=120
    )


def test_empty_numeric_keys_mean_the_default():
    unset, empty = _run({}), _run({k: "" for k in KEYS})
    assert unset.returncode == 0, unset.stderr[-2000:]
    assert empty.returncode == 0, empty.stderr[-2000:]
    a, b = json.loads(unset.stdout.strip().splitlines()[-1]), json.loads(empty.stdout.strip().splitlines()[-1])
    assert a == b
    assert a["access"] == 15 and a["refresh"] == 7 and a["pool"]["maxPoolSize"] == 40 and a["timeout"] == 60.0


def test_a_set_value_still_wins():
    r = _run({"ACCESS_TOKEN_MINUTES": "30", "MONGO_MAX_POOL": "12"})
    d = json.loads(r.stdout.strip().splitlines()[-1])
    assert d["access"] == 30 and d["pool"]["maxPoolSize"] == 12


def test_a_non_number_still_stops_the_start():
    r = _run({"ACCESS_TOKEN_MINUTES": "abc"})
    assert r.returncode != 0 and "ValueError" in r.stderr
