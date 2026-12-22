"""LR1 (REQ-1880…1888, JRN-1255…1259, 1263, 1264): Launch reset on a fresh company of its own. Only its Owner; the dry
run changes nothing; a wrong phrase / PIN refuses before any backup; a run deletes the business records, keeps the setup,
staff, PINs and links, frees the flats, restarts numbering, writes one history row; every other company is untouched;
a second run within 10 minutes is refused."""

import hashlib
import json
import os
import re
import time
import uuid

import pytest
import requests

from core import company_scope as cs
from services import staff_auth as S
from tests.conftest import TEST_PASSWORD, session_token
from tests.test_mc2_company import API, DB, _create, _h

PIN = "582913"


def _id():
    return str(uuid.uuid4())


def _hash(cid):
    out = {}
    for c in sorted(DB.list_collection_names()):
        if c.startswith("system.") or c in {
            "audit_logs",
            "login_events",
            "notifications",
            "trends_watermarks",
            *cs.READ_MODELS,
        }:
            continue
        for d in DB[c].find({"company_id": cid}, {"_id": 0}).sort("id", 1):
            for k in ("overdue_notified", "nudged_on"):  # the test server's own reminder jobs mark these
                d.pop(k, None)
            if c == "settings" and d.get("key") in ("integrity_last_heal", "integrity_last_report", "alerts_notified"):
                continue  # the test server's own integrity-heal / alerts jobs write these per company
            k = f"{c}:{d.get('key') or d.get('id')}"
            out[k] = json.dumps(d, sort_keys=True, default=str)
    return out


@pytest.fixture(scope="module")
def co():
    _, out = _create()
    cid = DB.companies.find_one({"company_code": out["company_code"]})["id"]
    code = DB.companies.find_one({"id": cid})["company_code"]
    owner = DB.users.find_one({"company_id": cid, "is_company_owner": True})
    DB.users.update_one({"id": owner["id"]}, {"$set": {"pin_hash": S.hash_pin(PIN)}})
    pid, bid, fid, bk, cu = _id(), _id(), _id(), _id(), _id()
    DB.projects.insert_one(
        {"id": pid, "company_id": cid, "name": "LR1 Towers", "code": "LR1", "status": "Planning", "is_active": True}
    )
    DB.blocks.insert_one({"id": bid, "company_id": cid, "project_id": pid, "name": "A", "code": "A", "is_active": True})
    DB.flats.insert_one({"id": fid, "company_id": cid, "project_id": pid, "block_id": bid, "flat_number": "101", "floor": 1,
                         "position": 1, "status": "Booked", "booking_id": bk, "is_active": True})  # fmt: skip
    DB.customers.insert_one(
        {
            "id": cu,
            "company_id": cid,
            "name": "LR1 Test",
            "full_name": "LR1 Test",
            "phone": "9000000001",
            "customer_number": "CUST-2627-0001",
        }
    )
    DB.counters.insert_one({"company_id": cid, "scope": "customer_number", "key": "2627", "seq": 41})
    return {"cid": cid, "code": code, "h": _h(out["access_token"]), "fid": fid, "pid": pid}


def _post(h, body):
    return requests.post(f"{API}/admin/launch-reset/run", headers=h, json=body, timeout=60)


def test_only_the_owner(co):
    sa = (
        []
        if os.environ.get("OWNER_BOOTSTRAP_EMAIL", "").lower() == "admin@kkt.in"
        else [_h(session_token("admin@kkt.in", TEST_PASSWORD))]
    )
    for h in ({}, {"Authorization": "Bearer not-an-erp-token"}, *sa):  # no token, an owner-app key, a Super Admin
        assert requests.get(f"{API}/admin/launch-reset", headers=h, timeout=30).status_code == 403
        assert _post(h, {"phrase": "x", "pin": "1"}).status_code == 403


def test_dry_run_changes_nothing(co):
    before = _hash(co["cid"])
    r = requests.get(f"{API}/admin/launch-reset", headers=co["h"], timeout=60)
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["phrase"] == f"RESET {co['code']} FOR LAUNCH" and d["projects"] == ["LR1 Towers"]
    assert d["delete"]["customers"] == 1 and d["keep"]["flats"] == 1
    off = requests.get(f"{API}/admin/launch-reset?keep_setup=false", headers=co["h"], timeout=60).json()
    assert off["delete"]["projects"] == 1 and "flats" not in off["keep"]
    assert _hash(co["cid"]) == before


def test_wrong_phrase_or_pin_refuses_before_any_backup(co):
    n = DB.backup_runs.count_documents({})
    assert _post(co["h"], {"phrase": "RESET IT", "pin": PIN}).json()["code"] == "PHRASE_MISMATCH"
    assert _post(co["h"], {"phrase": f"RESET {co['code']} FOR LAUNCH", "pin": "000000"}).json()["code"] == "WRONG_PIN"
    assert DB.backup_runs.count_documents({}) == n and DB.customers.count_documents({"company_id": co["cid"]}) == 1


def _settled():
    for _ in range(120):  # the test server's start-up work (heal, stamps) must be over before hashing
        if (requests.get(f"{API}/health", timeout=30).json().get("startup") or {}).get("phase") == "done":
            return
        time.sleep(1)


def test_run_keep_setup_then_refuse_a_second_within_10_minutes(co):
    _settled()
    _, o2 = _create()  # a second fresh company with its own records: must stay byte-identical
    c2 = DB.companies.find_one({"company_code": o2["company_code"]})["id"]
    DB.customers.insert_one(
        {"id": _id(), "company_id": c2, "name": "Other", "full_name": "Other", "phone": "9000000002"}
    )
    home = (DB.users.find_one({"email": os.environ.get("OWNER_BOOTSTRAP_EMAIL", "").lower()}) or {}).get("company_id")
    ids = [c2] + [c["id"] for c in DB.companies.find({"id": {"$nin": [co["cid"], c2, home]}}, {"id": 1}).limit(3)]
    others = {c: _hash(c) for c in ids}  # the home company is left out here: its background jobs write on their own
    r = _post(co["h"], {"keep_setup": True, "phrase": f"RESET {co['code']} FOR LAUNCH", "pin": PIN})
    assert r.status_code == 200, r.text
    for _ in range(240):
        st = requests.get(f"{API}/admin/launch-reset/status", headers=co["h"], timeout=30).json()
        if st.get("state") in ("done", "refused"):
            break
        time.sleep(1)
    assert st["state"] == "done" and st["backup_id"] and st["integrity_ok"], st
    cid = co["cid"]
    assert (
        DB.customers.count_documents({"company_id": cid}) == 0 and DB.counters.count_documents({"company_id": cid}) == 0
    )
    f = DB.flats.find_one({"id": co["fid"]})
    assert f["status"] == "Available" and not f.get("booking_id")
    assert (
        DB.projects.count_documents({"company_id": cid}) == 1
        and DB.users.find_one({"company_id": cid, "is_company_owner": True})["pin_hash"]
    )
    assert DB.audit_logs.count_documents({"company_id": cid, "action": "admin.launch_reset"}) == 1
    after = {c: _hash(c) for c in others}

    def _d(a, b):
        a, b = json.loads(a), json.loads(b or "{}")
        return {k: (b.get(k), a.get(k)) for k in set(a) | set(b) if a.get(k) != b.get(k)}

    diff = {
        c: {k: _d(after[c][k], others[c].get(k)) for k in after[c] if after[c][k] != others[c].get(k)} for c in others
    }
    assert after == others, {c: dict(list(v.items())[:3]) for c, v in diff.items() if v}
    again = _post(co["h"], {"keep_setup": True, "phrase": f"RESET {co['code']} FOR LAUNCH", "pin": PIN})
    assert again.status_code == 409 and again.json()["code"] == "TOO_SOON", again.text


def _audit_hash(cid):
    rows = DB.audit_logs.find({"company_id": cid}, {"_id": 0}).sort("id", 1)
    return hashlib.sha256(json.dumps(list(rows), sort_keys=True, default=str).encode()).hexdigest()


def test_lr2_activity_since_the_reset_and_older_on_demand(co):
    cid, h = co["cid"], co["h"]
    before = _audit_hash(cid)  # Q-1744: LR2 changes no audit row
    at = DB.companies.find_one({"id": cid})["launch_reset_last"]["started_at"]
    assert requests.get(f"{API}/auth/me", headers=h, timeout=30).json()["launch_reset_at"] == at
    since = requests.get(f"{API}/history", headers=h, params={"date_from": at, "limit": 50}, timeout=30).json()["items"]
    assert since and since[0]["action"] == "Launch reset" and all(r["at"] >= at for r in since)
    full = requests.get(f"{API}/history/count", headers=h, timeout=30).json()["count"]
    part = requests.get(f"{API}/history/count", headers=h, params={"date_from": at}, timeout=30).json()["count"]
    assert full > part >= 1
    _, o2 = _create()  # a company that never ran a reset: no floor
    assert requests.get(f"{API}/auth/me", headers=_h(o2["access_token"]), timeout=30).json()["launch_reset_at"] is None
    assert _audit_hash(cid) == before


def test_lr2_ready_for_launch_ticks_from_real_data_and_dismiss(co):
    cid, h = co["cid"], co["h"]
    r = requests.get(f"{API}/admin/launch-reset/ready", headers=h, timeout=30).json()
    keys = {i["key"]: i["done"] for i in r["items"]}
    assert r["show"] and "project" not in keys and keys["booking"] is False and keys["receipt"] is False
    assert keys["plan"] is False and keys["rates"] is False
    DB.users.insert_one({"id": _id(), "company_id": cid, "email": f"lr2-{_id()[:6]}@x.in", "name": "Staff", "password_hash": "x" * 60, "role_id": "r",
                         "is_active": True})  # fmt: skip
    st = {i["key"]: i for i in requests.get(f"{API}/admin/launch-reset/ready", headers=h, timeout=30).json()["items"]}
    assert st["staff"]["done"] is False and "1 without PIN" in st["staff"]["label"]
    DB.bookings.insert_one({"id": _id(), "company_id": cid, "booking_number": "BK-2627-0001", "status": "Active",
                           "project_id": co["pid"], "block_id": _id(), "flat_id": co["fid"], "customer_id": _id(),
                           "agreement_value_paise": 1, "cash_agreed_paise": 0, "account_agreed_paise": 1, "version": 1})  # fmt: skip
    keys = {
        i["key"]: i["done"]
        for i in requests.get(f"{API}/admin/launch-reset/ready", headers=h, timeout=30).json()["items"]
    }
    assert keys["booking"] is True
    assert requests.post(f"{API}/admin/launch-reset/ready/dismiss", headers=h, timeout=30).status_code == 200
    assert requests.get(f"{API}/admin/launch-reset/ready", headers=h, timeout=30).json()["show"] is False
    assert requests.get(f"{API}/admin/launch-reset/ready", timeout=30).status_code in (401, 403)


def test_lr2_summary_pdf_one_page_owner_only(co):
    cid, h = co["cid"], co["h"]
    before = _audit_hash(cid)
    row = DB.audit_logs.find_one({"company_id": cid, "action": "admin.launch_reset"})
    for p in ({}, {"audit_id": row["id"]}):
        r = requests.get(f"{API}/admin/launch-reset/summary.pdf", headers=h, params=p, timeout=60)
        assert r.status_code == 200 and r.content[:4] == b"%PDF", r.text[:200]
        assert len(re.findall(rb"/Type\s*/Page[^s]", r.content)) == 1
    assert row["after"]["kept"]["flats"] == 1 and row["after"]["started_at"]
    assert requests.get(f"{API}/admin/launch-reset/summary.pdf", timeout=30).status_code == 403
    _, o2 = _create()
    r = requests.get(f"{API}/admin/launch-reset/summary.pdf", headers=_h(o2["access_token"]), timeout=30)
    assert r.status_code == 404  # another company's Owner: no reset of his own, never this one's
    assert _audit_hash(cid) == before
