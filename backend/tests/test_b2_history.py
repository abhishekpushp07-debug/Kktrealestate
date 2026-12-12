"""B2 Global History + B2b (REQ-911…930, Q-169…175, JRN-500…509). Read-only history over audit_logs (+ archive) and
staff sign-ins; cursor pages; privacy follows the viewer; own codes admin.history.view / .export."""

import io
import json
import os
import re
import time
import uuid

import pytest
import requests
from pymongo import MongoClient

from tests.conftest import BASE, TEST_DB, TEST_PASSWORD, session_token

API = f"{BASE}/api"
LEAK = re.compile(r"p5|cash|counter", re.I)
SECRET = re.compile(r"password_hash|mfa_secret|refresh_token|\$2[aby]\$", re.I)
DB = MongoClient(os.environ["MONGO_URL"])[TEST_DB]


def _h(email):
    return {"Authorization": f"Bearer {session_token(email, TEST_PASSWORD)}"}


@pytest.fixture(scope="module")
def viewer():
    return _h("tscheck.b2view@kkt.in")


@pytest.fixture(scope="module")
def owner():
    return _h("tscheck.b2owner@kkt.in")


def _scan(rows) -> str:
    """Labels and values only: a person's own name / role (test data like "No-P5 Projects") is data, not a hint."""
    return json.dumps([{k: v for k, v in r.items() if k != "person"} for r in rows], ensure_ascii=False)


def _pages(h, params, n=5, limit=50):
    rows, cur = [], None
    for _ in range(n):
        r = requests.get(
            f"{API}/history", params={**params, "limit": limit, **({"cursor": cur} if cur else {})}, headers=h
        )
        assert r.status_code == 200, r.text
        rows += r.json()["items"]
        if not (cur := r.json()["next_cursor"]):
            break
    return rows


def test_q175_codes_are_new_and_no_existing_role_gets_them():
    from permissions import PERMISSION_SET, SYSTEM_ROLES

    assert {"admin.history.view", "admin.history.export"} <= PERMISSION_SET
    assert not [
        n for n, s in SYSTEM_ROLES.items() if {"admin.history.view", "admin.history.export"} & set(s["permissions"])
    ]
    holders = [
        r["name"] for r in DB.roles.find({"permissions": {"$in": ["admin.history.view", "admin.history.export"]}})
    ]
    assert all(n.startswith("tscheck-b2") for n in holders), holders


def test_jrn509_who_can_see_it(viewer):
    acc = _h("accounts@kkt.in")
    assert requests.get(f"{API}/history", headers=acc).status_code == 403
    assert requests.get(f"{API}/audit-logs?page_size=5", headers=acc).status_code == 200  # old page unchanged
    v2 = _h("tscheck.b2view2@kkt.in")
    assert requests.get(f"{API}/history?limit=5", headers=v2).status_code == 200
    assert requests.post(f"{API}/history/exports", json={"format": "xlsx"}, headers=v2).status_code == 403


def test_read_only_no_edit_delete_undo_routes():
    from server import app

    bad = [(m, r.path) for r in app.routes if getattr(r, "path", "").startswith("/api/history")
           for m in getattr(r, "methods", set()) if m in {"PUT", "PATCH", "DELETE"} or (m == "POST" and r.path != "/api/history/exports")]  # fmt: skip
    assert not bad, bad


@pytest.mark.load_sensitive  # exact company count: drain other tests' deferred auto documents (REQ-111) first
def test_cursor_pages_ordered_no_overlap_and_count_agrees(owner):
    rows = _pages(owner, {}, n=4, limit=25)
    keys = [(r["at"], r["id"]) for r in rows]
    assert len(keys) == len(set(keys)) and keys == sorted(keys, reverse=True)
    mod = next(r["module"] for r in rows if r["kind"] != "login")
    c = requests.get(f"{API}/history/count", params={"modules": mod}, headers=owner).json()["count"]
    cid = DB.users.find_one({"email": "tscheck.b2owner@kkt.in"})["company_id"]
    assert c == DB.audit_logs.count_documents({"company_id": cid, "module_name": mod})
    assert requests.get(f"{API}/history", params={"cursor": "garbage"}, headers=owner).status_code == 400


def test_plain_row_shape_person_tag_and_phone_filter(owner):
    """JRN-506: name · role · phone · person ID on the row; picking the person by phone filters to their rows."""
    opts = requests.get(f"{API}/history/options", headers=owner).json()
    me = next(p for p in opts["people"] if p.get("phone") == "9876500022")
    rows = _pages(owner, {"people": me["id"]}, n=2)
    assert rows and all(r["person"]["id"] == me["id"] for r in rows)
    p = rows[0]["person"]
    assert p["name"] and p["role"] and p["phone"] == "9876500022" and p["code"].startswith("U-")
    for r in _pages(owner, {}, n=1):
        assert r["at_ist"] and r["action"] and r["module"] and "before" not in r and "after" not in r


def test_jrn507_sign_in_rows_unknown_masked_never_a_password(owner):
    email = "tscheck.b2view2@kkt.in"
    t = session_token(email, TEST_PASSWORD)
    requests.post(f"{API}/auth/logout", headers={"Authorization": f"Bearer {t}"})
    requests.post(f"{API}/auth/login", json={"email": email, "password": "Wrong-pass-123"})
    ghost = f"tscheck.ghost{uuid.uuid4().hex[:6]}@kkt.in"
    requests.post(f"{API}/auth/login", json={"email": ghost, "password": "Wrong-pass-123"})
    time.sleep(0.5)
    rows = _pages(owner, {"modules": "Sign-in"}, n=1)
    acts = {r["action"] for r in rows if r["person"].get("phone") == "9876500022"}
    assert {"Signed in", "Signed out", "Sign-in failed"} <= acts, acts
    unk = next(r for r in rows if r["person"]["name"] == "Unknown")
    assert (
        ghost not in json.dumps(unk) and unk["person"]["code"].startswith(ghost[:2]) and "•••" in unk["person"]["code"]
    )
    blob = json.dumps(rows)
    assert "Wrong-pass-123" not in blob and TEST_PASSWORD not in blob and not SECRET.search(blob)
    assert all(r["changes"][0]["label"] == "IP" for r in rows)
    c = requests.get(f"{API}/history/count", params={"modules": "Sign-in"}, headers=owner).json()["count"]
    kkt = DB.users.find_one({"email": "admin@kkt.in"})["company_id"]  # MC2: sign-in history is per company
    assert c == DB.login_events.count_documents({"account_id": {"$exists": False}, "company_id": {"$in": [kkt, None]}})
    old = requests.get(f"{API}/audit-logs/login-events?page_size=100", headers=owner).json()["items"]
    assert not [x for x in old if x.get("event") == "sign_out"]  # the old page is unchanged


def _p5_row():
    return DB.audit_logs.find_one({"after.payment_mode_name": "Cash"}, {"_id": 0, "id": 1, "entity_id": 1})


def test_p5_rows_hidden_and_no_hint_for_a_non_p5_viewer(viewer, owner):
    """REQ-917 / A1 leak rule on list, filters, detail, record story, ±30 min and options."""
    blob = _scan(_pages(viewer, {}, n=6, limit=100)) + _scan(_pages(viewer, {"modules": "Payment"}, n=3, limit=100))
    blob += json.dumps(requests.get(f"{API}/history/options", headers=viewer).json()["modules"])
    assert not LEAK.search(blob), LEAK.search(blob)
    row = _p5_row()
    if row:
        assert requests.get(f"{API}/history/{row['id']}", headers=viewer).status_code == 404
        assert requests.get(f"{API}/history/{row['id']}/around", headers=viewer).status_code == 404
        story = requests.get(
            f"{API}/history/record", params={"entity_type": "payment", "entity_id": row["entity_id"]}, headers=viewer
        )
        assert story.json()["items"] == []
        assert requests.get(f"{API}/history/{row['id']}", headers=owner).status_code == 200  # Owner sees it


def test_kyc_masked_and_secrets_never_shown(owner):
    row = DB.audit_logs.find_one({"changed_fields.field": {"$in": ["pan", "aadhaar"]}}, {"_id": 0, "id": 1})
    if row:
        d = requests.get(f"{API}/history/{row['id']}", headers=owner).json()
        for c in d["changes"]:
            if c["field"] in ("pan", "aadhaar"):
                assert c["new"] in ("•••• (masked)", "—") and c["old"] in ("•••• (masked)", "—"), c
    users = DB.audit_logs.find_one({"entity_type": "user", "action": {"$regex": "create$"}}, {"_id": 0, "id": 1})
    if users:
        assert not SECRET.search(requests.get(f"{API}/history/{users['id']}", headers=owner).text)


def test_detail_record_story_and_around(owner):
    r = next(x for x in _pages(owner, {"modules": "Booking"}, n=1) if x["record"]["id"])
    d = requests.get(f"{API}/history/{r['id']}", headers=owner).json()
    assert d["changes_total"] == len(d["changes"]) and d["record"]["id"] == r["record"]["id"]
    story = requests.get(
        f"{API}/history/record",
        params={"entity_type": r["record"]["type"], "entity_id": r["record"]["id"]},
        headers=owner,
    ).json()["items"]
    assert r["id"] in {x["id"] for x in story} and [x["at"] for x in story] == sorted(x["at"] for x in story)
    near = requests.get(f"{API}/history/{r['id']}/around", headers=owner).json()
    assert r["id"] in {x["id"] for x in near["items"]} and all(
        x["person"]["id"] == r["person"]["id"] for x in near["items"]
    )


def test_record_search_includes_archive(owner):
    """REQ-914: a record number finds its rows in hot and archive (a tscheck archive row in the test DB)."""
    b = DB.bookings.find_one(
        {"booking_number": {"$exists": True}}, {"_id": 0, "id": 1, "booking_number": 1, "company_id": 1}
    )
    rid = str(uuid.uuid4())
    DB.audit_logs_archive.insert_one({"id": rid, "company_id": b["company_id"], "actor_id": "system", "actor_name": "tscheck",
                                      "action": "booking.update", "module_name": "Booking", "entity_type": "booking",
                                      "entity_id": b["id"], "record_label": b["booking_number"],
                                      "changed_fields": [{"field": "remarks", "label": "Remarks", "old": "a", "new": "b", "kind": "text"}],
                                      "created_at": "2020-01-01T00:00:00+00:00"})  # fmt: skip
    rows = _pages(owner, {"q": b["booking_number"]}, n=20, limit=100)
    assert rid in {r["id"] for r in rows if r["archived"]}
    hot_only = requests.get(
        f"{API}/history", params={"q": b["booking_number"], "archive": "false", "limit": 100}, headers=owner
    ).json()
    assert rid not in {r["id"] for r in hot_only["items"]}


def test_jrn508_employee_activity_counts_equal_a_direct_count(owner):
    me = DB.users.find_one({"email": "admin@kkt.in"})
    a = requests.get(f"{API}/history/people/{me['id']}/activity", headers=owner).json()
    from datetime import datetime, timedelta, timezone

    ist = timezone(timedelta(hours=5, minutes=30))
    day = datetime.now(ist).replace(hour=0, minute=0, second=0, microsecond=0)
    month = day.replace(day=1).astimezone(timezone.utc).isoformat()
    direct = DB.audit_logs.count_documents(
        {"company_id": me["company_id"], "actor_id": me["id"], "created_at": {"$gte": month}}
    )
    by = a["counts"]["month"]["by_module"]
    assert (
        sum(v for m, v in by.items() if m != "Sign-in") == direct and sum(by.values()) == a["counts"]["month"]["total"]
    )
    assert by.get("Sign-in", 0) == DB.login_events.count_documents({"user_id": me["id"], "created_at": {"$gte": month}})
    c = {k: a["counts"][k]["total"] for k in ("today", "week", "month")}
    assert c["today"] <= c["week"] and c["today"] <= c["month"]  # a week may start before the month (1st of a month)
    assert a["person"]["name"] == me["name"]


def _export(h, fmt, filters):
    j = requests.post(f"{API}/history/exports", json={"format": fmt, "filters": filters}, headers=h).json()
    for _ in range(120):
        s = requests.get(f"{API}/history/exports/{j['id']}", headers=h).json()
        if s["status"] != "running":
            break
        time.sleep(0.5)
    assert s["status"] == "ready", s
    return j["id"], requests.get(f"{API}/history/exports/{j['id']}/file", headers=h).content


def test_exports_background_filtered_private_and_audited(viewer):
    from openpyxl import load_workbook

    jid, x = _export(viewer, "xlsx", {"modules": "Payment"})
    ws = load_workbook(io.BytesIO(x)).active
    cells = " ".join(str(c.value) for row in ws.iter_rows() for c in row if c.value is not None)
    assert "Filters — Modules: Payment" in cells and not LEAK.search(cells)
    _jid, pdf = _export(viewer, "pdf", {"modules": "Payment"})
    assert pdf[:4] == b"%PDF"
    from pypdf import PdfReader

    txt = " ".join(p.extract_text() for p in PdfReader(io.BytesIO(pdf)).pages)
    n = len(PdfReader(io.BytesIO(pdf)).pages)
    assert f"Page 1 of {n}" in txt and "Modules: Payment" in txt and not LEAK.search(txt)
    assert DB.audit_logs.find_one({"action": "history.export", "entity_id": jid})


def test_r1_pdf_never_too_large_for_a_page():
    """B2-r1 bug 1: a row with huge values / many changes still fits; pages numbered "Page x of y"."""
    from pypdf import PdfReader

    from routers.history import _pdf

    big = {"at_ist": "01 Jan 2026, 10:00 AM", "person": {"name": "tscheck " + "x" * 3000, "role": "R"}, "action": "edited booking",
           "module": "Booking", "record": {"label": "B" * 2000},
           "changes": [{"label": f"Field {i}", "old": "o" * 5000, "new": ["n"] * 900} for i in range(3)], "changes_total": 40}  # fmt: skip
    pdf = _pdf([big] * 700, "Filters — none", False)
    pages = PdfReader(io.BytesIO(pdf)).pages
    assert (
        f"Page {len(pages)} of {len(pages)}" in pages[-1].extract_text() and "Filters — none" in pages[3].extract_text()
    )


def test_r1_employee_activity_equals_history_count(owner):
    me = DB.users.find_one({"email": "tscheck.b2view2@kkt.in"})
    a = requests.get(f"{API}/history/people/{me['id']}/activity", headers=owner).json()
    for k in ("today", "week", "month"):
        c = requests.get(
            f"{API}/history/count", params={"people": me["id"], "date_from": a["counts"][k]["date_from"]}, headers=owner
        ).json()
        assert a["counts"][k]["total"] == c["count"], (k, a["counts"][k], c)


def test_r1_system_rows_name_the_job(owner):
    rows = _pages(owner, {"people": "system"}, n=3, limit=100)
    assert rows and all(
        r["person"]["name"].startswith("System — ") and r["person"]["name"] != "System — " for r in rows
    )
    from services.history import job_name

    assert job_name({"actor_name": "System", "action": "flat.hold_expired"}) == "Hold expiry"
    assert job_name({"actor_name": "SLA job", "action": "service.sla_breach"}) == "SLA job"
    assert job_name({"actor_name": "System", "action": "reminder.skipped"}) == "Reminder automation"
