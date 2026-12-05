"""Round 3 (deploy prep): migration heartbeat + holder-only report, first-boot bucket race + switch-on retry, confirm
rollback, export / PDF secrets, public media only when public, JRN-293 / 290 / 292 report columns, loan tie."""

import asyncio
import hashlib
import json
import os
import subprocess
import sys
import time
import uuid

import pytest
import requests
from pymongo import MongoClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import supa  # noqa: E402
from tests.conftest import BASE, TEST_DB  # noqa: E402
from tests.test_phase3sb import _png, _sign  # noqa: E402
from tests.test_phase3sb_review import _emergent_keys, _probe_env  # noqa: E402

DB = MongoClient(os.environ["MONGO_URL"])[TEST_DB]
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = f"{BASE}/api"


def _hdr(email="admin@kkt.in"):
    r = requests.post(f"{API}/auth/login", json={"email": email, "password": os.environ["TEST_PASSWORD"]}, timeout=30)
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture(scope="module")
def A():
    return _hdr()


# ---- 4: lease heartbeat on time + report writes only by the holder ---------------------------------------------
SLOW = r"""
import asyncio, json, os, sys
sys.path.insert(0, os.environ["HERE"])
from services import media, leader
from db import db
leader.ME = leader.ME + ":" + sys.argv[1]
async def items():
    async for d in db.mig_probe.find({}, {"_id": 0}):
        yield ("mig_probe", d["id"], "storage_key", None, d["storage_key"], "image/png", "photo", None, d.get("created_at"))
media._items = items
real = media.storage.get_object
async def slow(k):
    await asyncio.sleep(float(os.environ["SLOW_S"]))  # one item longer than the lease TTL
    return await real(k)
media.storage.get_object = slow
out = asyncio.run(media._migration_runner())
print(json.dumps({"ran": out is not None, "copied": (out or {}).get("copied")}))
"""


def test_heartbeat_keeps_one_runner_through_an_item_longer_than_the_ttl(migration_lock):
    src = _emergent_keys(2)
    DB.mig_probe.drop()
    DB.mig_probe.insert_many([{"id": f"slow-{i}", "storage_key": k} for i, k in enumerate(src)])
    DB.settings.delete_one({"key": "media_migration"})
    DB.locks.delete_one({"name": "media_migration"})
    env = {**_probe_env(), "SLOW_S": "5"}  # TTL 3 s
    try:
        ps = [subprocess.Popen([sys.executable, "-c", SLOW, n], cwd=HERE, env=env, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, text=True) for n in ("a", "b")]  # fmt: skip
        outs = [json.loads(p.communicate(timeout=150)[0].strip().splitlines()[-1]) for p in ps]
        rep = DB.settings.find_one({"key": "media_migration"})["value"]
        assert sum(o["ran"] and (o["copied"] or 0) > 0 for o in outs) == 1, outs  # one runner did the copying
        assert rep["copied"] == 2 and rep["state"] == "done", rep
        assert DB.mig_probe.count_documents({"storage_key": {"$regex": "^sb:"}}) == 2
    finally:
        DB.mig_probe.drop()
        DB.settings.delete_one({"key": "media_migration"})


NONHOLDER = r"""
import asyncio, json, os, sys
sys.path.insert(0, os.environ["HERE"])
from services import media, leader
from db import db
async def main():
    from datetime import UTC, datetime, timedelta
    await db.locks.update_one({"name": media.MIG_LOCK}, {"$set": {"owner": "someone-else",
        "expires_at": datetime.now(UTC) + timedelta(seconds=60)}}, upsert=True)
    return await media._write_report({"state": "running", "copied": 999})
print(json.dumps(asyncio.run(main())))
"""


def test_report_write_refused_for_a_non_holder(migration_lock):
    DB.settings.update_one({"key": "media_migration"}, {"$set": {"value": {"state": "done", "copied": 1}}}, upsert=True)
    try:
        p = subprocess.run(
            [sys.executable, "-c", NONHOLDER], cwd=HERE, env=_probe_env(), capture_output=True, text=True, timeout=60
        )
        assert p.stdout.strip().splitlines()[-1] == "false", p.stderr[-400:]
        assert DB.settings.find_one({"key": "media_migration"})["value"]["copied"] == 1
    finally:
        DB.locks.delete_one({"name": "media_migration"})
        DB.settings.delete_one({"key": "media_migration"})


# ---- 5: first-boot bucket race + routing retry without a restart -------------------------------------------------
def test_bucket_created_by_another_worker_counts_as_success(monkeypatch):
    calls = []

    class R:
        def __init__(self, body):
            self.body = body

        def json(self):
            return self.body

    async def fake_req(method, p, **kw):
        calls.append((method, p))
        if method == "GET" and p == "/bucket":
            return R([])  # not there yet when this worker looked
        if method == "POST":
            raise supa.Rejected(409, '{"error":"Duplicate","message":"The resource already exists"}')
        if method == "GET":
            return R({"id": p.rsplit("/", 1)[-1], "public": False, "file_size_limit": 1, "allowed_mime_types": []})
        return R({})

    monkeypatch.setattr(supa, "req", fake_req)
    asyncio.run(supa.ensure_buckets())
    assert supa._ready["buckets"] is True
    assert ("POST", "/bucket") in calls and any(m == "PUT" for m, _ in calls), calls


def test_switch_on_retries_a_failed_bucket_check(monkeypatch):
    from services import media

    seq = [supa.Unavailable("blip"), {"switched_on": False, "why": "bucket check failed"}, {"switched_on": True}]

    async def fake():
        x = seq.pop(0)
        if isinstance(x, Exception):
            raise x
        return x

    monkeypatch.setattr(media, "switch_on", fake)
    assert asyncio.run(media.switch_on_until_ready(every=0, tries=5)) == {"switched_on": True}
    assert not seq


# ---- 6: a confirm that fails after the files insert leaves no stray KYC row --------------------------------------
ROLLBACK = r"""
import asyncio, json, os, sys
sys.path.insert(0, os.environ["HERE"])
from starlette.requests import Request
from routers import media as M
from db import db
async def boom(*a, **k):
    raise RuntimeError("audit store down")
M.write_audit = boom
async def main():
    up = await db.media_uploads.find_one({"id": sys.argv[1]}, {"_id": 0})
    user = await db.users.find_one({"email": "admin@kkt.in"}, {"_id": 0})
    req = Request({"type": "http", "headers": [], "client": ("127.0.0.1", 1), "method": "POST", "path": "/"})
    try:
        await M._confirm(up, req, user)
    except RuntimeError as e:
        return str(e)
print(json.dumps(asyncio.run(main())))
"""


def test_confirm_rollback_removes_the_stray_kyc_row(A):
    co = f"co-rb-{uuid.uuid4().hex[:8]}"
    meta = {"entity_type": "co_applicant", "entity_id": co, "kind": "kyc_pan"}
    first = _png(seed=61)
    s1 = _sign(A, "pan.png", first, **meta).json()
    requests.put(s1["signed_url"], data=first, headers={"Content-Type": "image/png"}, timeout=30)
    c1 = requests.post(f"{API}/media/uploads/{s1['upload_id']}/confirm", headers=A, timeout=30)
    assert c1.status_code == 201, c1.text
    second = _png(seed=62)
    s2 = _sign(A, "pan2.png", second, **meta).json()
    requests.put(s2["signed_url"], data=second, headers={"Content-Type": "image/png"}, timeout=30)
    p = subprocess.run([sys.executable, "-c", ROLLBACK, s2["upload_id"]], cwd=HERE, env=_probe_env(),
                       capture_output=True, text=True, timeout=60)  # fmt: skip
    assert "audit store down" in p.stdout, p.stderr[-600:]
    live = list(DB.files.find({"entity_id": co, "kind": "kyc_pan", "is_active": True}, {"_id": 0, "id": 1}))
    assert [x["id"] for x in live] == [c1.json()["id"]], live  # the earlier PAN is live again, no stray row
    stray = DB.files.find_one({"entity_id": co, "sha256": hashlib.sha256(second).hexdigest()})
    assert stray is None or (stray["is_active"] is False and stray.get("rolled_back")), stray
    DB.files.delete_many({"entity_id": co})


# ---- 7: no literal secret fallbacks; export link bound to the company --------------------------------------------
@pytest.mark.parametrize("mod", ["routers.exports", "services.pdf"])
def test_no_literal_secret_fallback(mod):
    env = {**os.environ, "JWT_SECRET": "", "SECRET_KEY": "", "ENCRYPTION_KEY": ""}
    code = f"import {mod} as m; getattr(m, 'verify_code', None) and m.verify_code('x', 'y')"
    r = subprocess.run([sys.executable, "-c", code], cwd=HERE, env=env, capture_output=True, text=True)
    assert r.returncode != 0 and "JWT_SECRET" in r.stderr, r.stderr[-300:]


def test_export_link_is_bound_to_the_company():
    from routers.exports import _sign

    now = DB.companies.find_one({}, {"id": 1})["id"]
    eid = f"exp-{uuid.uuid4().hex[:8]}"
    DB.exports.insert_one({"id": eid, "company_id": "co-other", "status": "DONE", "file": "x.csv"})
    try:
        exp = int(time.time()) + 300
        assert requests.get(f"{API}/exports/{eid}/download?exp={exp}&c={now}&sig={_sign(eid, exp, now)}",
                            timeout=30).status_code == 404  # fmt: skip
        assert requests.get(f"{API}/exports/{eid}/download?exp={exp}&c=co-other&sig={_sign(eid, exp, now)}",
                            timeout=30).status_code in (401, 403)  # fmt: skip
    finally:
        DB.exports.delete_one({"id": eid})


# ---- 8: public media only what is meant to be public ---------------------------------------------------------------
def test_public_photo_needs_show_on_website_and_a_published_project():
    p = DB.construction_photos.find_one({"is_active": True})
    pid = p["id"]
    try:
        DB.construction_photos.update_one(
            {"id": pid}, {"$set": {"visible_to_customers": True, "show_on_website": False}}
        )
        assert requests.get(f"{API}/public/media/photo/{pid}", timeout=30).status_code == 404  # portal-only ≠ public
    finally:
        DB.construction_photos.update_one(
            {"id": pid}, {"$set": {k: p.get(k) for k in ("visible_to_customers", "show_on_website")}}
        )


def test_unpublished_project_cover_needs_the_staff_signature(A, publish_lock):
    from tests.locks import shared_record
    from tests.test_project_cover import JPG

    with shared_record("sgh-photos"):
        p = next(x for x in requests.get(f"{API}/projects", headers=A, params={"page_size": 50}).json()["items"]
                 if x["code"] == "SGH")  # fmt: skip
        before = requests.get(f"{API}/projects/{p['id']}/photos", headers=A).json()
        r = requests.post(f"{API}/projects/{p['id']}/cover", headers=A, files={"file": ("c.jpg", JPG, "image/jpeg")})
        assert r.status_code == 201, r.text
        url = r.json()["cover_image_url"]
        bare = url.split("&s=")[0]
        try:
            DB.projects.update_one({"id": p["id"]}, {"$set": {"website.is_published": False}})
            assert "s=" in url and requests.get(f"{BASE}{url}", timeout=30).status_code == 200  # staff screens
            assert requests.get(f"{BASE}{bare}", timeout=30).status_code == 404  # not public while unpublished
            assert requests.get(f"{BASE}{bare}&s=forged", timeout=30).status_code == 404
            DB.projects.update_one({"id": p["id"]}, {"$set": {"website.is_published": True}})
            assert requests.get(f"{BASE}{bare}", timeout=30).status_code == 200  # published: public again
        finally:
            DB.projects.update_one({"id": p["id"]}, {"$set": {"website.is_published": True}})
            new_id = requests.get(f"{API}/projects/{p['id']}", headers=A).json()["cover_photo_id"]
            requests.delete(f"{API}/projects/{p['id']}/photos/{new_id}", headers=A)
            requests.put(f"{API}/projects/{p['id']}/photos/order", headers=A,
                         json={"ids": [x["id"] for x in before["photos"]], "cover_id": before["cover_photo_id"]})  # fmt: skip


# ---- R1: JRN-293 / 290 / 292 + loan tie -----------------------------------------------------------------------------
def _rep(h, key, **f):
    r = requests.post(f"{API}/universal/reports/{key}", json={"filters": f}, headers=h, timeout=60)
    assert r.status_code == 200, r.text
    return r.json()


def test_method_analysis_defaults_to_the_fy_and_ties_to_collections(A):
    d = _rep(A, "method-analysis")
    fy = d["period"]["from"]
    assert fy.endswith("-04-01") and d["period"]["to"] == d["as_of"]
    cv = requests.get(f"{API}/reports/collections-v2", params={"from_date": fy, "to_date": d["period"]["to"]},
                      headers=A, timeout=60).json()["totals"]  # fmt: skip
    assert d["total"] == cv["total_paise"]
    assert sum(g["total"] for g in d["groups"]) == d["total"]
    assert all(m["month"] >= fy[:7] for g in d["groups"] for m in g["months"])
    assert {c["state"] for c in d["cheques"]} <= {"Cleared", "Pending", "Bounced"}
    assert "Home loan" in d["method_order"] and all("receipt_number" in r for r in d["receipts"])
    narrow = _rep(A, "method-analysis", receipt_from=f"{fy[:4]}-05-01", receipt_to=f"{fy[:4]}-05-31")
    assert narrow["period"] == {"from": f"{fy[:4]}-05-01", "to": f"{fy[:4]}-05-31"} and narrow["total"] <= d["total"]


def test_company_summary_and_dues_list_carry_the_new_columns(A):
    cs = _rep(A, "company-summary")
    t = cs["towers"]["rows"][0]
    for k in ("area_sqft", "progress_pct", "cash_received", "account_self", "home_loan", "refunds_owed"):
        assert k in t, k
    assert cs["money_total"] == sum(m["value"] for m in cs["money_sources"])
    dl = _rep(A, "dues-list")
    r = dl["groups"][0]["rows"][0]
    for k in ("phone", "last_payment", "next_due_date", "cash_dues", "account_dues", "band_0_30", "band_90p"):
        assert k in r, k


def test_disbursement_rows_tie_to_project_loans(A):
    cs = _rep(A, "company-summary")
    ms = requests.get(f"{API}/project-loans/money/all-sources", headers=A, timeout=30).json()
    assert sum(d["amount"] for d in cs["disbursements"]) == ms["project_loan_paise"]


# ---- D1: first publish copies the preview keys into prod → dormant, zero Supabase calls -------------------------
def _d1_env(monkeypatch, ref):
    monkeypatch.setenv("ERP_PUBLIC_URL", "https://kkt.billpe.com")
    monkeypatch.setenv("KKT_SUPABASE_URL", f"https://{ref}.supabase.co")
    monkeypatch.setenv("KKT_SUPABASE_KEY", "k")
    monkeypatch.setenv("SUPABASE_PREVIEW_PROJECT_REF", "rkipwgdbrcttfvdwsdtw")
    calls = []

    async def areq(method, p, **kw):
        calls.append((method, p))
        raise AssertionError("no Supabase call allowed")

    def sreq(method, p, **kw):
        calls.append((method, p))
        raise AssertionError("no Supabase call allowed")

    monkeypatch.setattr(supa, "req", areq)
    monkeypatch.setattr(supa, "req_sync", sreq)
    return calls


def test_prod_folder_with_preview_project_stays_dormant(monkeypatch):
    from services import media

    calls = _d1_env(monkeypatch, "rkipwgdbrcttfvdwsdtw")
    smoked = []

    async def smoke():
        smoked.append(1)

    monkeypatch.setattr(media, "smoke_gate", smoke)
    monkeypatch.setattr(media, "start_migration", lambda: smoked.append("mig") or True)
    assert supa.env_name() == "prod" and supa.dormant() and not supa.active() and not supa.routing_on()
    out = asyncio.run(media.switch_on_until_ready(every=0, tries=3))
    assert out["switched_on"] is False
    st = asyncio.run(media.status())
    assert st["tone"] == "amber" and "Manage Publishes → Secrets" in st["message"]
    assert calls == [] and smoked == []


def test_prod_folder_with_another_project_switches_on(monkeypatch):
    from services import media

    calls = _d1_env(monkeypatch, "liveprojectref0000000")
    steps = []

    async def smoke():
        steps.append("smoke")

    async def buckets():
        steps.append("buckets")
        supa._ready["buckets"] = True
        return []

    async def rep():
        return {}

    monkeypatch.setattr(media, "smoke_gate", smoke)
    monkeypatch.setattr(supa, "ensure_buckets", buckets)
    monkeypatch.setattr(media, "_report", rep)
    monkeypatch.setattr(media, "start_migration", lambda: steps.append("migration") or True)
    monkeypatch.setitem(supa._ready, "buckets", False)
    assert not supa.dormant() and supa.active()
    out = asyncio.run(media.switch_on())
    assert out["switched_on"] is True and out["migration_started"] is True
    assert steps == ["smoke", "buckets", "migration"] and supa.routing_on()
    assert calls == []


def test_no_runtime_writes_under_the_reload_tree():
    from routers import exports
    from services import oc_parts_migration

    for p in (exports.EXPORT_DIR, oc_parts_migration.REPORT):
        assert not os.path.abspath(p).startswith("/app/"), p


# ---- D4: Supabase switches on only after a real request on ERP_PUBLIC_URL's own host -----------------------------
def _d4(monkeypatch, erp, ref="liveprojectref0000000", real=True):
    calls = _d1_env(monkeypatch, ref)
    monkeypatch.setenv("ERP_PUBLIC_URL", erp)
    monkeypatch.setattr(supa, "is_real", lambda: real)
    monkeypatch.setattr(supa, "_HOST", {"match": False, "mismatch": None})
    return calls


def _switch_steps(monkeypatch):
    from services import media

    steps = []

    async def smoke():
        steps.append("smoke")

    async def buckets():
        steps.append("buckets")
        supa._ready["buckets"] = True
        return []

    async def rep():
        return {}

    monkeypatch.setattr(media, "smoke_gate", smoke)
    monkeypatch.setattr(supa, "ensure_buckets", buckets)
    monkeypatch.setattr(media, "_report", rep)
    monkeypatch.setattr(media, "start_migration", lambda: steps.append("migration") or True)
    monkeypatch.setitem(supa._ready, "buckets", False)
    return media, steps


def test_d4_copied_preview_url_on_the_prod_site_stays_dormant_red(monkeypatch):
    calls = _d4(monkeypatch, "https://hindu-oa2-preview--14w2803g.preview.emergentagent.com")
    media, steps = _switch_steps(monkeypatch)
    for h, p in (("10.0.3.7", "/api/health"), ("localhost:8001", "/api/x"), ("backend.svc.cluster.local", "/api/x")):
        supa.note_host(h, p)  # probes and internal hosts never count
    assert not supa.host_ok() and supa.host_mismatch() is None
    supa.note_host("kkt.billpe.com", "/api/auth/me")
    assert not supa.active() and supa.host_mismatch() == ("flat-ledger-11.preview.emergentagent.com", "kkt.billpe.com")
    out = asyncio.run(media.switch_on_until_ready(every=0, tries=2))
    st = asyncio.run(media.status())
    assert out["switched_on"] is False and st["tone"] == "red" and "Manage Publishes → Secrets" in st["message"]
    assert calls == [] and steps == []


def test_d4_prod_url_on_the_preview_site_stays_dormant(monkeypatch):
    calls = _d4(monkeypatch, "https://kkt.billpe.com")
    supa.note_host("flat-ledger-11.preview.emergentagent.com", "/api/auth/me")
    assert not supa.active() and supa.host_mismatch()[1] == "flat-ledger-11.preview.emergentagent.com"
    assert calls == []


def test_d4_matching_host_switches_on_preview_and_prod(monkeypatch):
    for erp, host in (("https://hindu-oa2-preview--14w2803g.preview.emergentagent.com", "flat-ledger-11.preview.emergentagent.com"),
                      ("https://kkt.billpe.com", "kkt.billpe.com")):  # fmt: skip
        ref = "rkipwgdbrcttfvdwsdtw" if "preview" in erp else "liveprojectref0000000"
        calls = _d4(monkeypatch, erp, ref)
        media, steps = _switch_steps(monkeypatch)
        assert not supa.active()  # nothing before the first real request
        supa.note_host(f"{host}, 10.0.0.1", "/api/dashboard")
        assert supa.active() and supa.routing_on() is False
        out = asyncio.run(media.switch_on())
        assert out["switched_on"] is True and steps == ["smoke", "buckets", "migration"] and calls == [], erp


# ---- D5: demo refresh / reseed refused unless preview host + demo DB; demo logins host-gated ----------------------
def test_d5_demo_refresh_and_reseed_refused_outside_the_preview_demo(monkeypatch):
    from routers import demo_refresh as DR
    from services import owner_bootstrap as OB

    async def marked():
        return True

    async def unmarked():
        return False

    monkeypatch.setenv("DEMO_AUTO_REFRESH", "true")
    monkeypatch.setattr(DR, "demo_marked", marked)
    cases = [
        (set(), "https://hindu-oa2-preview--14w2803g.preview.emergentagent.com", "not served a request"),
        ({"kkt.billpe.com"}, "https://hindu-oa2-preview--14w2803g.preview.emergentagent.com", "not a preview host"),
        ({"x.preview.emergentagent.com"}, "https://kkt.billpe.com", "ERP_PUBLIC_URL"),
    ]
    for seen, erp, why in cases:
        monkeypatch.setattr(OB, "_SEEN_HOSTS", set(seen))
        monkeypatch.setenv("ERP_PUBLIC_URL", erp)
        assert why in (asyncio.run(DR.hard_guard()) or ""), (seen, erp)
    monkeypatch.setattr(OB, "_SEEN_HOSTS", {"x.preview.emergentagent.com"})
    monkeypatch.setenv("ERP_PUBLIC_URL", "https://hindu-oa2-preview--14w2803g.preview.emergentagent.com")
    assert asyncio.run(DR.hard_guard()) is None
    monkeypatch.setattr(DR, "demo_marked", unmarked)
    assert "not marked" in asyncio.run(DR.hard_guard())


def test_d5_demo_logins_are_host_gated():
    from types import SimpleNamespace

    from services.owner_bootstrap import demo_login_allowed

    def req(h):
        return SimpleNamespace(headers={"x-forwarded-host": h})

    assert demo_login_allowed(req("flat-ledger-11.preview.emergentagent.com"))
    for h in ("kkt.billpe.com", "flat-ledger-11.emergent.host", "evil.preview.emergentagent.com.attacker.io"):
        assert not demo_login_allowed(req(h)), h


# ---- D6: apex ≡ www for the D4 host match; the live site never allows demo logins ------------------------------
def test_d6_apex_and_www_are_one_site_nothing_else(monkeypatch):
    for erp in ("https://www.billpe.com", "https://billpe.com"):
        for host in ("www.billpe.com", "billpe.com"):
            calls = _d4(monkeypatch, erp, "liveprojectref0000000")
            supa.note_host(host, "/api/dashboard")
            assert supa.active() and supa.host_mismatch() is None and calls == [], (erp, host)
    for host in ("www.billpe.com.evil.io", "evilbillpe.com", "kkt.billpe.com", "www.www.billpe.com", "app.billpe.com"):
        _d4(monkeypatch, "https://www.billpe.com", "liveprojectref0000000")
        supa.note_host(host, "/api/dashboard")
        assert not supa.active() and supa.host_mismatch() == ("www.billpe.com", host), host


def test_d6_demo_logins_refused_on_billpe_apex_and_www(monkeypatch):
    from types import SimpleNamespace

    from services.owner_bootstrap import demo_login_allowed

    def req(h):
        return SimpleNamespace(headers={"x-forwarded-host": h})

    monkeypatch.setenv("ERP_PUBLIC_URL", "https://www.billpe.com")
    for extra in ("", "billpe.com,www.billpe.com,*.billpe.com*"):  # even a live-slot DEMO_LOGIN_HOSTS can't re-open it
        monkeypatch.setenv("DEMO_LOGIN_HOSTS", extra)
        for h in ("billpe.com", "www.billpe.com"):
            assert not demo_login_allowed(req(h)), (extra, h)
    monkeypatch.setenv("DEMO_LOGIN_HOSTS", "")
    for h in ("www.billpe.com.evil.io", "billpe.com.evil.io"):
        assert not demo_login_allowed(req(h)), h
    assert demo_login_allowed(req("flat-ledger-11.preview.emergentagent.com"))


# ---- iteration_31: only an authenticated staff request can verify / diagnose the host; no latch -------------------
def test_d4_authenticated_foreign_before_verification_red_then_match_verifies(monkeypatch):
    from services import media

    calls = _d4(monkeypatch, "https://www.billpe.com")
    supa.note_host("kkt.billpe.com", "/api/auth/me")
    assert not supa.active() and supa.host_mismatch() == ("www.billpe.com", "kkt.billpe.com")
    assert asyncio.run(media.status())["tone"] == "red" and calls == []  # nothing touched Supabase before verification
    supa.note_host("billpe.com", "/api/dashboard")  # a later matching authenticated request verifies + clears red
    assert supa.active() and supa.host_mismatch() is None  # status()'s red branch is keyed on host_mismatch()


def test_d4_foreign_host_after_verification_stays_on(monkeypatch):
    _d4(monkeypatch, "https://www.billpe.com")
    supa.note_host("www.billpe.com", "/api/auth/me")
    for h in ("evil.io", "www.billpe.com.evil.io", "flat-ledger-11.preview.emergentagent.com"):
        supa.note_host(h, "/api/dashboard")
    assert supa.active() and supa.host_mismatch() is None


def test_d4_prod_with_preview_url_and_only_billpe_hosts_stays_dormant(monkeypatch):
    calls = _d4(monkeypatch, "https://hindu-oa2-preview--14w2803g.preview.emergentagent.com")
    for h in ("www.billpe.com", "billpe.com"):
        supa.note_host(h, "/api/auth/me")
    assert not supa.active() and supa.host_mismatch()[1] == "billpe.com" and calls == []


def test_unauthenticated_foreign_host_changes_nothing(admin_headers):
    """End to end on the private test backend: anonymous requests on a spoofed host never reach the host state."""
    spoof = f"spoof-{uuid.uuid4().hex[:8]}.example.com"
    hdr = {"X-Forwarded-Host": spoof}
    requests.get(f"{BASE}/api/auth/login-options", headers=hdr, timeout=15)
    requests.post(f"{BASE}/api/auth/login", json={"email": "nobody@kkt.in", "password": "x"}, headers=hdr, timeout=15)
    requests.get(f"{BASE}/api/dashboard", headers=hdr, timeout=15)  # no session → 401
    ops = requests.get(f"{BASE}/api/admin/ops", headers=admin_headers, timeout=30).json()
    assert spoof not in json.dumps(ops.get("supabase_storage"))
    db = MongoClient(os.environ["MONGO_URL"])[TEST_DB]
    assert not db.served_hosts.find_one({"host": spoof})
    from dotenv import dotenv_values

    erp = (
        os.environ.get("ERP_PUBLIC_URL")
        or dotenv_values(os.path.join(os.path.dirname(__file__), "..", ".env"))["ERP_PUBLIC_URL"]
    )
    own = (__import__("urllib.parse").parse.urlparse(erp).hostname or "").lower()
    authed = f"www.{own}"  # same site as the shared backend (verifies, never turns it red); a demo host for D5
    r = requests.get(f"{BASE}/api/auth/me", headers={**admin_headers, "X-Forwarded-Host": authed}, timeout=15)
    assert r.status_code == 200 and db.served_hosts.find_one({"host": authed})
    db.served_hosts.delete_one({"host": authed})
    ops = requests.get(f"{BASE}/api/admin/ops", headers=admin_headers, timeout=30).json()
    assert ops["supabase_storage"]["tone"] != "red", ops["supabase_storage"]
