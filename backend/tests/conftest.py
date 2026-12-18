"""Shared test session: ONE login per account per session (avoids the 10/60s login rate limit) — transparently applied to every test
that calls `requests.post(.../auth/login)` or `requests.post(.../portal/auth/login)` by caching the first successful response."""

import atexit
import logging
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest
import requests
from dotenv import load_dotenv

from tests.story_anchors import bk

# The app's business day is IST (services.clock); tests that say "today" (date.today()) must mean the same day, also
# between 00:00 and 05:30 IST when the container's UTC date is still yesterday. Inherited by xdist workers + private backend.
os.environ["TZ"] = "Asia/Kolkata"
time.tzset()

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
if "REACT_APP_BACKEND_URL" not in os.environ:
    fe = os.path.join(os.path.dirname(__file__), "..", "..", "frontend", ".env")
    if os.path.exists(fe):
        for line in Path(fe).read_text().splitlines(True):
            if line.startswith("REACT_APP_BACKEND_URL="):
                os.environ["REACT_APP_BACKEND_URL"] = line.split("=", 1)[1].strip()

BASE = os.environ.get("REACT_APP_BACKEND_URL", "http://localhost:8001").rstrip("/")
TEST_PASSWORD = (
    os.environ.get("TEST_PASSWORD") or os.environ["DEMO_PASSWORD"]
)  # seeded-user password (backend/.env); never a literal in source
# ---------------------------------------------------------------------------------------------------------------------------------
# R0d — TEST DB ISOLATION. The suite NEVER runs against the preview database. The controller process snapshots the preview story DB
# into `kkt_test` (deterministic story output == fixture), starts a private backend on :8011 bound to it, and points every test there.
# Opt-outs: KKT_TEST_EXTERNAL=1 (public preview URL, read-only smoke) · KKT_TEST_USE_PREVIEW=1 (legacy, forbidden in CI).
# CI: `cd backend && python -m pytest -q` (conftest does the rest; needs mongod + LOGIN_RATE_LIMIT_BYPASS_TOKEN in the process env).
# ---------------------------------------------------------------------------------------------------------------------------------
PREVIEW_DB = os.environ.get("KKT_PREVIEW_DB") or os.environ["DB_NAME"]
os.environ["KKT_PREVIEW_DB"] = (
    PREVIEW_DB  # workers inherit DB_NAME=kkt_test; remember the real preview name for the never-touch assertion
)
# 3S REQ-467: the suite (this process, every worker, the private backend) uses the local fake storage server, and the
# guard refuses any write to the real Emergent File & media storage (KKT_STORAGE_SMOKE=1 allows one ≤ 1 KB check).
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from tools import fake_storage as _fake_storage  # noqa: E402

_fake_storage.use_fake()
from tools import fake_supabase as _fake_supabase  # noqa: E402

_fake_supabase.use_fake()  # 3SB: every upload in the suite goes to the local fake Supabase (0 real writes)
TEST_DB = os.environ.get("KKT_TEST_DB", "kkt_test")
TEST_PORT = int(os.environ.get("KKT_TEST_PORT", "8021"))
SITEPE_PORT = TEST_PORT + 1076  # CX: the SitePe stand-in (tests/lab only), one per shard
SITEPE_STANDIN = f"http://127.0.0.1:{SITEPE_PORT}"
_server_proc = None


def _raise_mongod_fd_limit():
    """Local-box guard: mongod ships with a 1024 soft nofile limit; three WiredTiger DBs (~320 files each) + the suite's
    connections cross it and mongod fasserts (TooManyFilesOpen → 'connection closed' flakes). Best effort, root only."""
    try:
        for pid in subprocess.run(["pgrep", "-x", "mongod"], capture_output=True, text=True).stdout.split():
            cur = [ln for ln in Path(f"/proc/{pid}/limits").read_text().splitlines() if ln.startswith("Max open files")]
            if cur and int(cur[0].split()[3]) < 8192:
                subprocess.run(["prlimit", "--pid", pid, "--nofile=65536:1048576"], check=False)
    except Exception as e:  # noqa: BLE001
        print("mongod fd limit guard skipped:", e)


def _refuse_snapshot_mid_rebuild(src):
    """A snapshot taken while a story rebuild runs has wiped/half-seeded collections (pytest_run1: no seeded tower templates)."""
    import fcntl

    try:
        with open("/tmp/kkt_reseed.lock", "a+") as fh:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fcntl.flock(fh, fcntl.LOCK_UN)
    except BlockingIOError:
        raise RuntimeError(
            "a reseed is running on the preview DB — wait for it to finish, then run the suite"
        ) from None
    # 3T: tester lineage (tscheck customers / towers / projects / types / plans) in the copy makes story checks fail
    if os.environ.get("KKT_ALLOW_TSCHECK") != "1":
        ts = {"$regex": "^tscheck"}
        home = (src.platform_settings.find_one({"key": "home_company_id"}) or {}).get("value")
        own = {"company_id": home} if home else {}  # MC2: tscheck companies hold tscheck rows by design
        FIXTURE = {
            "blocks": "tscheck-a4 Tower",
            "customers": "tscheck-a5 Visited",
            "projects": "tscheck-a6 Project",
        }  # approved A4/A5 fixtures
        left = {
            c: n
            for c, f in (
                ("customers", "full_name"),
                ("blocks", "name"),
                ("projects", "name"),
                ("flat_types", "name"),
                ("payment_plans", "name"),
            )
            # A4: the approved, idempotent tscheck-a4 fixture tower (tools/seed_a4.py) is not tester lineage
            if (
                n := src[c].count_documents(
                    {"$and": [{f: ts}, {f: {"$ne": FIXTURE[c]}}, own]} if c in FIXTURE else {f: ts, **own}
                )
            )
        }
        if left:
            raise RuntimeError(
                f"tester lineage on the preview DB {left} — run tools/purge_tester.py first (or KKT_ALLOW_TSCHECK=1)"
            )
    story = src.settings.find_one({"key": "story"}, {"_id": 0, "value": 1})
    if story is not None and not story.get("value"):
        raise RuntimeError("preview story rebuild has not finished (settings.story marker unset) — wait, then rerun")


_SNAP_LOCK: list = []


def _back_to_emergent_originals():
    """3SB: the preview's migrated records point at the REAL Supabase project, which the suite never touches (fake only).
    On the test copy, every record goes back to its kept Emergent original, so tests read what they read before."""
    from pymongo import MongoClient

    d = MongoClient(os.environ["MONGO_URL"])[TEST_DB]
    for c in d.list_collection_names():
        d[c].update_many(
            {"legacy_storage_key": {"$type": "string"}},
            [{"$set": {"storage_key": "$legacy_storage_key"}}, {"$unset": "legacy_storage_key"}],
        )
        d[c].update_many(
            {"legacy_cover_storage_key": {"$type": "string"}},
            [{"$set": {"cover_storage_key": "$legacy_cover_storage_key"}}, {"$unset": "legacy_cover_storage_key"}],
        )
        for arr in ("photos", "attachments"):
            for doc in d[c].find({f"{arr}.legacy_storage_key": {"$type": "string"}}, {"_id": 1, arr: 1}):
                items = [
                    {
                        **{k: v for k, v in a.items() if k != "legacy_storage_key"},
                        "storage_key": a["legacy_storage_key"],
                    }
                    if isinstance(a, dict) and a.get("legacy_storage_key")
                    else a
                    for a in doc[arr]
                ]
                d[c].update_one({"_id": doc["_id"]}, {"$set": {arr: items}})


def _snapshot_preview_into_test_db():
    _raise_mongod_fd_limit()
    import fcntl

    from pymongo import MongoClient

    cli = MongoClient(os.environ["MONGO_URL"])
    src, dst = cli[PREVIEW_DB], cli[TEST_DB]
    _refuse_snapshot_mid_rebuild(src)
    snap_lock = open("/tmp/kkt_test_snapshot.lock", "a+")  # noqa: SIM115 — the nightly demo refresh skips while held
    fcntl.flock(snap_lock, fcntl.LOCK_EX)
    _SNAP_LOCK.append(snap_lock)
    cli.drop_database(TEST_DB)
    for name in src.list_collection_names():
        if name in ("publish_hold", "publish_note"):  # a paused preview's hold must not pause the test backend
            continue
        batch = []  # streamed in bounded batches: audit_logs alone is > 500 MB (a whole-collection list OOM-killed the pod)
        for doc in src[name].find({}).batch_size(1000):
            batch.append(doc)
            if len(batch) == 1000:
                dst[name].insert_many(batch, ordered=False)
                batch = []
        if batch:
            dst[name].insert_many(batch, ordered=False)
        for ix in src[name].list_indexes():
            if ix["name"] != "_id_":
                opts = {k: v for k, v in ix.items() if k not in ("key", "v", "ns", "name")}
                dst[name].create_index(list(ix["key"].items()), name=ix["name"], **opts)
    for info in src.list_collections():  # schema validators travel with the snapshot
        v = (info.get("options") or {}).get("validator")
        if v:
            if info["name"] not in dst.list_collection_names():
                dst.create_collection(info["name"])
            dst.command(
                "collMod",
                info["name"],
                validator=v,
                validationLevel=info["options"].get("validationLevel", "strict"),
                validationAction=info["options"].get("validationAction", "error"),
            )
    dst.leases.delete_many({})  # let the private backend run its own (idempotent) startup on the copy
    # 3A: the legacy suite exercises the proportional split; 3A tests switch a project to p5_first explicitly
    dst.projects.update_many({"billing_rule": {"$exists": False}}, {"$set": {"billing_rule": "proportional"}})
    dst.settings.update_one(
        {"key": "test_db_marker"}, {"$set": {"value": True, "source": PREVIEW_DB, "at": time.time()}}, upsert=True
    )
    while _SNAP_LOCK:
        _SNAP_LOCK.pop().close()


STORY_LOGIC_FILE = "/tmp/kkt_story_logic.json"


def _story_logic_on_snapshot():
    """REQ-36/38 checks run on the untouched snapshot (tests create back-dated/partial records later)."""
    import json

    from pymongo import MongoClient

    from services import clock
    from tools.story_logic_check import bands, check, followups, gaps, next_stage

    db = MongoClient(os.environ["MONGO_URL"])[TEST_DB]
    as_of = ((db.settings.find_one({"key": "story"}) or {}).get("value") or {}).get("as_of") or clock.today_iso()
    band_problems, band_totals = bands(db, as_of)  # REQ-58: expectations follow the story's own as-of date
    stage_problems, stages = next_stage(db)
    fu_problems, fu_count = followups(db, as_of)
    result = {
        "followups": fu_problems,
        "followups_count": fu_count,
        "chronology": check(db, clock.today_iso()),
        "gaps": gaps(db),
        "as_of": as_of,
        "bands": band_problems,
        "band_totals": band_totals,
        "next_stage": stage_problems,
        "next_stages": stages,
    }
    with open(STORY_LOGIC_FILE, "w") as fh:
        json.dump(result, fh)


PURGE_SCAN_FILE = (
    f"/tmp/kkt_purge_scan_{TEST_DB}_{TEST_PORT}.json"  # per session (its db + port); xdist workers share it
)


def _purge_scan_on_snapshot():
    """Q-4: hard-purge dry run on the untouched snapshot, before any test creates QA data."""
    import json

    hb = {"X-Rate-Limit-Bypass": BYPASS_TOKEN}
    login = requests.post(
        f"http://127.0.0.1:{TEST_PORT}/api/auth/login",
        json={"email": "admin@kkt.in", "password": TEST_PASSWORD},
        headers=hb,
        timeout=30,
    )
    login.raise_for_status()
    r = requests.post(
        f"http://127.0.0.1:{TEST_PORT}/api/admin/hard-purge",
        json={"dry_run": True},
        headers={**hb, "Authorization": f"Bearer {login.json()['access_token']}"},
        timeout=120,
    )
    r.raise_for_status()
    with open(PURGE_SCAN_FILE, "w") as fh:
        json.dump(r.json(), fh)


def _start_sitepe_standin() -> str:
    """CX: SitePe's published door, rebuilt in tests/lab/sitepe_standin.py; its key lives only in this test session."""
    import secrets

    key = f"spk_suite_{secrets.token_urlsafe(12)}"
    here = os.path.dirname(__file__)
    proc = subprocess.Popen(
        [sys.executable, os.path.join(here, "lab", "sitepe_standin.py"), "--port", str(SITEPE_PORT), "--key", key],
        cwd=os.path.join(here, ".."), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )  # fmt: skip
    atexit.register(proc.kill)
    for _ in range(30):
        try:
            if requests.get(f"{SITEPE_STANDIN}/lab/calls", timeout=1).status_code == 200:
                return key
        except requests.exceptions.RequestException:
            time.sleep(0.5)
    raise RuntimeError("SitePe stand-in did not start")


def _start_private_backend():
    import atexit
    import subprocess

    global _server_proc
    env = {
        **os.environ,
        "DB_NAME": TEST_DB,
        "LOGIN_RATE_LIMIT_BYPASS_TOKEN": BYPASS_TOKEN,
        "SEEDER_AS_OF_ENABLED": "true",
        "KKT_ROLE": "test",
        "KKT_SELF_BASE": f"http://127.0.0.1:{TEST_PORT}",
        "BACKUP_ENABLED": "0",
        "KKT_JOB_SETTLE_S": "0",  # tests expect the scheduler at once
        "DEMO_AUTO_REFRESH": "false",  # the private test backend never rebuilds its snapshot DB at 03:00 IST
        "ACCESS_TOKEN_MINUTES": "60",  # one cached login per account per session must outlive a slow full run
        "KKT_STORAGE_URL": os.environ["KKT_STORAGE_URL"],
        "KKT_STORAGE_GUARD": "1",
        # the shared mongod accepts ~409 connections (current + available); 4 shards × private backends × 40 sockets
        # exhausted it and new sockets were closed ("AutoReconnect: connection closed") — the iteration_70 flake
        "MONGO_MAX_POOL": os.environ.get("KKT_TEST_MONGO_POOL", "12"),
        "SITEPE_BASE_URL": SITEPE_STANDIN,  # CX: the product talks to the stand-in, never to sitepe.app
        "SITEPE_CLIENT_KEY": _start_sitepe_standin(),
    }  # test servers never mongodump (filled the shared volume once)
    with open("/tmp/kkt_test_backend.log", "w") as log:  # the child keeps its own dup of the fd
        _server_proc = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "server:app",
                "--host",
                "127.0.0.1",
                "--port",
                str(TEST_PORT),
                "--log-level",
                "warning",
                "--timeout-keep-alive",
                "120",
            ],
            cwd=os.path.join(os.path.dirname(__file__), ".."),
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
        )
    atexit.register(lambda: _server_proc and _server_proc.kill())
    for _ in range(90):
        try:
            if requests.get(f"http://127.0.0.1:{TEST_PORT}/api/health", timeout=2).status_code == 200:
                return
        except requests.exceptions.RequestException:
            pass
        if _server_proc.poll() is not None:
            raise RuntimeError("private test backend died: see /tmp/kkt_test_backend.log")
        time.sleep(1)
    raise RuntimeError("private test backend did not become healthy")


BYPASS_TOKEN = os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", "kkt-test-bypass-local")
if os.environ.get("KKT_TEST_EXTERNAL"):
    pass  # read-only smoke against the public URL (no DB assertions possible)
elif os.environ.get("KKT_TEST_USE_PREVIEW"):
    try:
        if requests.get("http://localhost:8001/api/health", timeout=2).status_code == 200:
            BASE = "http://localhost:8001"
    except requests.exceptions.RequestException:
        pass
else:
    if (
        not os.environ.get("PYTEST_XDIST_WORKER") and os.environ.get("DB_NAME") != TEST_DB
    ):  # controller: snapshot + start once
        _snapshot_preview_into_test_db()
        _back_to_emergent_originals()
        _story_logic_on_snapshot()
        _start_private_backend()
        _purge_scan_on_snapshot()
    os.environ.setdefault("KKT_TEST_SESSION", str(time.time()))  # flat_claims scope, inherited by xdist workers
    os.environ["DB_NAME"] = TEST_DB  # inherited by xdist workers (spawned after this import)
    BASE = f"http://127.0.0.1:{TEST_PORT}"
    assert os.environ["DB_NAME"] != PREVIEW_DB, "tests must never target the preview DB"
os.environ["REACT_APP_BACKEND_URL"] = BASE
# Test-only rate-limit bypass: the token lives in the test process + local supervisor env only (asserted absent from .env in test_hardening).
BYPASS = os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", "kkt-test-bypass-local")
_orig_request = requests.Session.request


def _cost_flat(self, root, hh, flat_id, amount):
    """Set a Flat cost (flat line fixed = amount) on an uncosted test flat; gives it a saleable area if it has none."""
    fc = _orig_request(self, "GET", f"{root}/flat-cost/{flat_id}", headers=hh).json()
    if fc.get("ready") or fc.get("locked") or not amount:
        return fc
    if not fc.get("saleable_sqft"):
        f = _orig_request(self, "GET", f"{root}/flats/{flat_id}", headers=hh).json()
        _orig_request(
            self,
            "PATCH",
            f"{root}/flats/{flat_id}",
            json={"saleable_sqft": 1000, "version": f.get("version")},
            headers=hh,
        )
        fc = _orig_request(self, "GET", f"{root}/flat-cost/{flat_id}", headers=hh).json()
    line = {"mode": "fixed", "rate": None, "amount": amount}
    _orig_request(
        self,
        "PUT",
        f"{root}/flat-cost/{flat_id}",
        json={"flat": line, "parking": None, "maintenance": None, "others": [], "version": fc.get("version")},
        headers=hh,
    )
    return _orig_request(self, "GET", f"{root}/flat-cost/{flat_id}", headers=hh).json()


def _v2_transfer(self, url, kwargs):
    """3J: a transfer prices the new flat from its Flat cost — cost it (flat line = its list price) first."""
    body = kwargs.get("json")
    if not isinstance(body, dict) or not body.get("new_flat_id"):
        return
    root = url.split("/api/")[0] + "/api"
    hh = {
        k: v for k, v in (kwargs.get("headers") or {}).items() if k.lower() not in ("idempotency-key", "content-type")
    }
    f = _orig_request(self, "GET", f"{root}/flats/{body['new_flat_id']}", headers=hh).json()
    _cost_flat(self, root, hh, body["new_flat_id"], round(float(f.get("price") or 0)))


def _v2_body(self, url, kwargs):
    """3J REQ-399: new bookings are v2 only. Legacy suites still post old-model bodies (agreement_value / cash / account);
    turn them into the v2 path the product now requires — cost the flat if needed (flat line = agreement value), then send
    the price card with the same P5 mode / total before GST. `X-Raw-Body: 1` sends a body untouched (refusal tests)."""
    h = dict(kwargs.get("headers") or {})
    body = kwargs.get("json")
    if (
        h.pop("X-Raw-Body", None)
        or not isinstance(body, dict)
        or "price" in body
        or body.get("agreement_value") is None
    ):
        kwargs["headers"] = h
        return kwargs
    root = url.split("/api/")[0] + "/api"
    hh = {k: v for k, v in h.items() if k.lower() not in ("idempotency-key", "content-type")}
    agr = round(float(body["agreement_value"]))
    listed = round(
        float(_orig_request(self, "GET", f"{root}/flats/{body['flat_id']}", headers=hh).json().get("price") or 0)
    )
    fc = _cost_flat(
        self, root, hh, body["flat_id"], max(listed, agr)
    )  # list price on the flat line; below it = discount
    p5 = round(float(body.get("cash_agreed") or 0))
    if p5 >= agr:  # v2: Account must be > ₹0 — keep a ₹100 Account share
        p5 = agr - 100
    # a discount = agreed below the list price the test read (and below the cost card's flat line)
    flat_line = (fc.get("totals") or {}).get("flat") or listed
    disc = max(0, min(listed, flat_line) - agr) if listed else 0  # no list price → nothing to be below
    price = {"discount_mode": "total", "discount_total": disc, "p5": p5}
    if body.get("agreement_gst_percent") is not None:
        price["gst_account_percent"] = body["agreement_gst_percent"]
    new = {
        k: v
        for k, v in body.items()
        if k not in ("agreement_value", "cash_agreed", "account_agreed", "other_charges", "agreement_gst_percent")
    }
    kwargs["json"] = {**new, "price": price}
    kwargs["headers"] = h
    return kwargs


def _bypass_request(self, method, url, **kwargs):
    if isinstance(url, str) and "/objstore/" in url and not url.startswith("http://127.0.0.1:"):
        raise AssertionError(f"REAL_STORAGE_FORBIDDEN: a test reached the real File & media storage ({url[:80]})")
    if isinstance(url, str) and "/api/" in url:
        h = dict(kwargs.get("headers") or {})
        h.setdefault("X-Rate-Limit-Bypass", BYPASS)
        kwargs["headers"] = h
        if method.upper() == "POST" and url.rstrip("/").endswith("/api/bookings"):
            kwargs = _v2_body(self, url, kwargs)
        elif method.upper() == "POST" and url.rstrip("/").endswith("/transfer") and "/api/bookings/" in url:
            _v2_transfer(self, url, kwargs)
    if "_POOL" in globals() and self is not _POOL and self.adapters is not _POOL.adapters:
        self.adapters = (
            _POOL.adapters
        )  # share one keep-alive pool: this pod has ~1k ephemeral ports and TIME_WAIT lasts 60 s
    for attempt in range(3):  # preview ingress occasionally drops a TCP connect; retry only connect-level failures
        try:
            return _orig_request(self, method, url, **kwargs)
        except requests.exceptions.ConnectTimeout:
            if attempt == 2:
                raise
            time.sleep(2)


requests.Session.request = _bypass_request
# One keep-alive pool for all module-level requests.* calls (fresh connection per call exhausts ephemeral ports against localhost).
_POOL = requests.Session()
_POOL.mount("http://", requests.adapters.HTTPAdapter(pool_connections=20, pool_maxsize=50))
_POOL.mount("https://", requests.adapters.HTTPAdapter(pool_connections=20, pool_maxsize=50))


def _pooled_request(method, url, **kwargs):
    return _POOL.request(method=method, url=url, **kwargs)


requests.api.request = _pooled_request
_orig_close = requests.Session.close
requests.Session.close = lambda self: None if self.adapters is _POOL.adapters else _orig_close(self)
try:
    import httpx as _hx

    _orig_hx = _hx.Client.request
    _HX_POOL = _hx.Client(timeout=30)

    def _bypass_hx(self, method, url, **kwargs):
        h = dict(kwargs.get("headers") or {})
        h.setdefault("X-Rate-Limit-Bypass", BYPASS)
        kwargs["headers"] = h
        return _orig_hx(self, method, url, **kwargs)

    _hx.Client.request = _bypass_hx

    def _hx_pooled(method, url, **kwargs):
        for k in ("trust_env", "verify", "cert", "proxy", "proxies"):
            kwargs.pop(k, None)
        return _HX_POOL.request(method, url, **kwargs)

    _hx._api.request = _hx_pooled
except ImportError:
    pass
_LOGIN_CACHE: dict[tuple, requests.Response] = {}
_real_post = requests.post
_real_session_post = requests.Session.post


NO_CACHE_FILES = (
    "test_el1_emergency_lock.py",  # EL1: sign-in while locked must reach the server
    "test_el2_screens.py",  # EL2: the same
    "test_phase_1_5.py",
    "test_phase_5.py",
    "test_phase_11a.py",
    "test_owner_bootstrap.py",
    "test_story_behaviours.py",
)  # MFA / refresh-rotation / session-revocation / host-gating tests need real logins


def _cache_key(url, kwargs):
    if not isinstance(url, str) or not url.rstrip("/").endswith(("/api/auth/login", "/api/portal/auth/login")):
        return None
    import traceback

    if any(f in frame.filename for frame in traceback.extract_stack() for f in NO_CACHE_FILES):
        return None
    body = kwargs.get("json")
    if not isinstance(body, dict):
        return None
    return (url.rstrip("/"), body.get("email") or body.get("phone"), body.get("password"))


_TOKEN_FILE = "/tmp/kkt_test_tokens.json"


def _file_get(key):
    """Cross-process (xdist) token share so the whole suite needs ≤1 real login per account."""
    try:
        import json
        import time

        d = json.loads(Path(_TOKEN_FILE).read_text())
        e = d.get("|".join(map(str, key)))
        if e and time.time() - e["at"] < 600:
            return e["body"]
    except Exception:
        logging.getLogger(__name__).debug("handled error", exc_info=True)
        return None


def _file_put(key, body):
    try:
        import json
        import time

        try:
            d = json.loads(Path(_TOKEN_FILE).read_text())
        except Exception:
            logging.getLogger(__name__).debug("handled error", exc_info=True)
            d = {}
        d["|".join(map(str, key))] = {"at": time.time(), "body": body}
        Path(_TOKEN_FILE).write_text(json.dumps(d))
    except Exception:
        logging.getLogger(__name__).debug("ignored non-fatal error", exc_info=True)


def _fake_requests_response(body):
    import json

    r = requests.Response()
    r.status_code = 200
    r._content = json.dumps(body).encode()
    r.headers["content-type"] = "application/json"
    return r


def _cached_post(url, *args, **kwargs):
    key = _cache_key(url, kwargs)
    if key and key in _LOGIN_CACHE:
        return _LOGIN_CACHE[key]
    if key:
        shared = _file_get(key)
        if shared:
            _LOGIN_CACHE[key] = _fake_requests_response(shared)
            return _LOGIN_CACHE[key]
    r = _real_post(url, *args, **kwargs)
    if key and r.status_code == 200:
        _LOGIN_CACHE[key] = r
        _file_put(key, r.json())
    return r


def _cached_session_post(self, url, *args, **kwargs):
    key = _cache_key(url, kwargs)
    if key and key in _LOGIN_CACHE:
        return _LOGIN_CACHE[key]
    if key:
        shared = _file_get(key)
        if shared:
            _LOGIN_CACHE[key] = _fake_requests_response(shared)
            return _LOGIN_CACHE[key]
    r = _real_session_post(self, url, *args, **kwargs)
    if key and r.status_code == 200:
        _LOGIN_CACHE[key] = r
        _file_put(key, r.json())
    return r


requests.post = _cached_post
requests.Session.post = _cached_session_post

try:  # several older suites use httpx for logins
    import httpx

    _real_httpx_post = httpx.post

    def _cached_httpx_post(url, *args, **kwargs):
        key = _cache_key(str(url), kwargs)
        if key and key in _LOGIN_CACHE:
            return _LOGIN_CACHE[key]
        if key:
            shared = _file_get(key)
            if shared:
                _LOGIN_CACHE[key] = httpx.Response(200, json=shared, request=httpx.Request("POST", str(url)))
                return _LOGIN_CACHE[key]
        r = _real_httpx_post(url, *args, **kwargs)
        if key and r.status_code == 200:
            _LOGIN_CACHE[key] = r
            _file_put(key, r.json())
        return r

    httpx.post = _cached_httpx_post
except ImportError:
    pass


_SESSION_T0 = None


def pytest_sessionstart(session):
    """Pristine state for one green run: clear QA debris left by interrupted runs (test towers/customers, stray MFA enrolments)."""
    global _SESSION_T0
    from datetime import UTC, datetime

    _SESSION_T0 = datetime.now(UTC)
    if not hasattr(session.config, "workerinput"):  # controller only
        try:
            os.remove(_TOKEN_FILE)
        except OSError:
            pass
    try:
        from pymongo import MongoClient

        d = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
        test_blocks = [b["id"] for b in d.blocks.find({"name": {"$regex": "^TEST_"}}, {"id": 1})]
        if test_blocks:
            d.flats.delete_many({"block_id": {"$in": test_blocks}})
            d.blocks.delete_many({"id": {"$in": test_blocks}})
        booked = {b["customer_id"] for b in d.bookings.find({}, {"customer_id": 1})}
        d.customers.delete_many(
            {"full_name": {"$regex": "^(TEST |Idem Test|Playwright)"}, "id": {"$nin": list(booked)}}
        )
        d.users.update_many(
            {"mfa_enabled": True},
            {"$set": {"mfa_enabled": False}, "$unset": {"mfa_secret": "", "mfa_recovery_codes": ""}},
        )
    except Exception as e:  # never block the run
        logging.getLogger(__name__).debug("handled error", exc_info=True)
        print("sessionstart cleanup skipped:", e)


def session_token(email: str, password: str) -> str:
    r = requests.post(f"{BASE}/api/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    return r.json()["access_token"]


@pytest.fixture(scope="session")
def base_url():
    return BASE


@pytest.fixture(scope="session")
def admin_headers():
    return {"Authorization": f"Bearer {session_token('admin@kkt.in', TEST_PASSWORD)}"}


@pytest.fixture(scope="session")
def anchor_booking(admin_headers):
    r = requests.get(f"{BASE}/api/bookings", params={"page_size": 50}, headers=admin_headers).json()
    items = r["items"] if isinstance(r, dict) else r
    anchor = bk("bounce")  # story anchor by role (numbers only go up across rebuilds)
    r = requests.get(f"{BASE}/api/bookings", params={"search": anchor, "page_size": 5}, headers=admin_headers).json()
    items = r["items"] if isinstance(r, dict) else r
    return next(b for b in items if b["booking_number"] == anchor)


# Phase H: the demo seed (seed_phase2/5/9 fixtures: owner's example BK-2526-0001 table, Tower B "18 %", 6 CMS testimonials,
# pre-switch price snapshot, Priya/Sunita/Santosh portal personas) is retired when the DB is the API-driven story dataset.
# Those tests assert the shape of the old raw-inserted fixtures and are skipped in story mode; the story has its own anchors
# (tests/test_story_headline.py).
def _story_mode() -> bool:
    try:
        from pymongo import MongoClient

        db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
        return bool(
            db.settings.find_one({"key": "story_mode", "value": True})
            or db.settings.find_one({"key": "story", "value.as_of": {"$exists": True}})
        )
    except Exception:
        logging.getLogger(__name__).debug("handled error", exc_info=True)
        return False


@pytest.fixture(scope="session")
def work_booking(admin_headers, anchor_booking):
    """A plain `story:ontime` booking from the snapshot (no anchor test reads it) — tests may post/reverse money against it
    without disturbing anchor assertions. Never a booking another test created (those get cancelled by their own cleanup)."""
    from datetime import datetime, timezone

    from pymongo import MongoClient

    db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    snap_at = datetime.fromtimestamp(db.settings.find_one({"key": "test_db_marker"})["at"], timezone.utc).isoformat()
    cand = db.bookings.find(
        {"status": "Active", "created_at": {"$lt": snap_at}, "remarks": "story:ontime"},
        {"_id": 0, "id": 1, "booking_number": 1},
    ).sort("booking_number", -1)
    picked = next(b for b in cand if b["booking_number"] != anchor_booking["booking_number"])
    return requests.get(f"{BASE}/api/bookings/{picked['id']}", headers=admin_headers).json()


# Cross-worker reader/writer lock: tests marked `load_sensitive` take an exclusive flock, every other test a shared one,
# so the marked tests run alone (no concurrent load from the other xdist worker) while everything else stays parallel.
_LOCK_PATH = os.path.join(os.path.dirname(__file__), ".load_sensitive.lock")


_LOCK_HELD = [False]  # this process already holds the flock (a test is running) → nested fixture setup must not re-lock


@pytest.fixture(autouse=True)
def _host_verified_in_process():
    """D4: in-process tests have served no request — treat this pytest process as host-verified (D4 tests override)."""
    import supa

    supa._HOST.update(match=True, mismatch=None)
    yield
    supa._HOST.update(match=True, mismatch=None)


def _drain():
    requests.post(
        f"{BASE}/api/admin/ops/after-commit/drain",
        headers={"Authorization": f"Bearer {session_token('admin@kkt.in', TEST_PASSWORD)}"},
        timeout=60,
    ).raise_for_status()


_MODULE_HELD = [False]


@pytest.fixture(scope="module", autouse=True)
def _load_sensitive_module(request):
    """ELT: a module marked `pytestmark = pytest.mark.load_sensitive` holds the exclusive lock from its first fixture to
    its last teardown, so a company lock kept by a module fixture never ends the other worker's sessions mid-run."""
    import fcntl

    marks = getattr(request.module, "pytestmark", [])
    if "load_sensitive" not in {m.name for m in (marks if isinstance(marks, list) else [marks])}:
        yield
        return
    with open(_LOCK_PATH, "a+") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        _MODULE_HELD[0] = True
        try:
            _drain()
            yield
        finally:
            _MODULE_HELD[0] = False
            fcntl.flock(fh, fcntl.LOCK_UN)


@pytest.fixture(autouse=True)
def _load_sensitive_lock(request):
    import fcntl

    if _MODULE_HELD[0]:  # ELT: the whole module already holds the exclusive lock
        yield
        return
    exclusive = request.node.get_closest_marker("load_sensitive") is not None
    with open(_LOCK_PATH, "a+") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH)
        _LOCK_HELD[0] = True
        if exclusive:  # other tests' after-commit work (REQ-111) may still be landing once their lock is released
            _drain()
        try:
            yield
        finally:
            _LOCK_HELD[0] = False
            fcntl.flock(fh, fcntl.LOCK_UN)


@pytest.hookimpl(hookwrapper=True)
def pytest_fixture_setup(fixturedef, request):
    """Module/session fixtures write too (setup runs before the per-test lock): take the shared lock around their setup
    so they never run while the other worker holds the exclusive `load_sensitive` lock."""
    import fcntl

    if (
        fixturedef.scope == "function"
        or _LOCK_HELD[0]
        or _MODULE_HELD[0]
        or fixturedef.argname == "_load_sensitive_module"
    ):
        yield
        return
    with open(_LOCK_PATH, "a+") as fh:
        fcntl.flock(fh, fcntl.LOCK_SH)
        try:
            yield
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_protocol(item, nextitem):
    """F3 (opt-in, PYTEST_RSS_LOG=<dir>): one line per test with this worker's RSS before/after, to find growth."""
    out = os.environ.get("PYTEST_RSS_LOG")
    if not out:
        yield
        return
    import psutil

    proc = psutil.Process()
    before = proc.memory_info().rss
    t0 = time.time()
    yield
    after = proc.memory_info().rss
    wid = os.environ.get("PYTEST_XDIST_WORKER", "main")
    with open(Path(out) / f"rss_{wid}.log", "a") as fh:
        fh.write(f"{before >> 20}\t{after >> 20}\t{(after - before) >> 20}\t{time.time() - t0:.1f}\t{item.nodeid}\n")


def pytest_sessionfinish(session, exitstatus):
    """A failed run keeps the private backend's log (next session overwrites /tmp/kkt_test_backend.log).
    3S REQ-467: the suite fails if any object reached the real File & media storage (ledger rows with real=True)."""
    if not os.environ.get("PYTEST_XDIST_WORKER"):
        from bson import ObjectId
        from pymongo import MongoClient

        # rows written during this session only (the DB copy carries the source database's own real rows)
        new = {"real": True, "_id": {"$gte": ObjectId.from_datetime(_SESSION_T0)}}
        n = MongoClient(os.environ["MONGO_URL"])[TEST_DB].storage_ledger.count_documents(new)
        print(f"\n[3S] real File & media storage writes this suite: {n}")
        sb = MongoClient(os.environ["MONGO_URL"])[TEST_DB].storage_ledger.count_documents(
            {**new, "provider": "supabase"}
        )
        print(f"[3SB] real Supabase writes this suite: {sb}")
        if n:
            session.exitstatus = 1
    if session.testsfailed and os.path.exists("/tmp/kkt_test_backend.log"):
        import glob
        import gzip
        import shutil

        d = "/root/kkt_qa_archive/test_logs"  # outside /app: never shipped. Same 9.8 GB disk as /app, so gzip + cap
        os.makedirs(d, exist_ok=True)
        with (
            open("/tmp/kkt_test_backend.log", "rb") as src,
            gzip.open(f"{d}/backend_{int(time.time())}.log.gz", "wb") as dst,
        ):
            shutil.copyfileobj(src, dst)
        for old in sorted(glob.glob(f"{d}/**/backend_*.log*", recursive=True), key=os.path.getmtime)[:-40]:
            os.remove(old)  # 5S S7: keep the newest 40 failed-run logs


def _migration_idle(timeout: float = 180) -> None:
    """A test that starts the server-side migration (switch-on, POST /media/migrate) may return while the test
    backend is still copying; its report would then land in the next test's window. Wait for no live lease."""
    from datetime import UTC, datetime

    from pymongo import MongoClient

    db = MongoClient(os.environ["MONGO_URL"])[TEST_DB]
    end = time.time() + timeout
    while db.locks.find_one({"name": "media_migration", "expires_at": {"$gt": datetime.now(UTC)}}):
        if time.time() > end:
            raise RuntimeError("server-side media migration still holds its lease after 180 s")
        time.sleep(0.5)


@pytest.fixture
def migration_lock():
    """The Supabase migration has one lease and one report per database: tests that drive it take turns across workers,
    and each turn starts and ends with the server-side migration idle (3V: the round3 flake)."""
    import fcntl

    with open(Path(__file__).with_name(".migration.lock"), "a+") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            _migration_idle()
            yield
            _migration_idle()
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)


@pytest.fixture
def publish_lock():
    """Tests that unpublish / republish a project website run one at a time (parallel workers share the projects)."""
    import fcntl

    with open("/tmp/kkt_project_publish.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


@pytest.fixture
def role_lock():
    """Held while a test switches a role's permissions (A1 Account-only) or relies on Masters staying unchanged."""
    import fcntl

    with open("/tmp/kkt_a1_accounts_role.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


@pytest.fixture(autouse=True)
def _fresh_motor_loop():
    """FLK1: an in-process test binds the shared motor client to its own event loop; once that loop closes, the next
    in-process test on the same worker got "Event loop is closed" (the xdist pairing). Every test starts unbound (the
    3S pattern several tests did by hand), so the order a shard split gives no longer matters."""
    import sys

    dbm = sys.modules.get("db")
    if dbm is not None and getattr(dbm, "client", None) is not None:
        dbm.client._io_loop = None
    yield
