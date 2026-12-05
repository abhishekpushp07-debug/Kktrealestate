"""3V-C REQ-725…727 / REQ-743: a file opens only for users who may view its parent record (same rule as that screen);
every rightful viewer still opens it; a refusal says "You don't have access to this file" and writes nothing;
the folder guard works both ways (prod never touches preview/, preview never touches prod/)."""

import os
import uuid

import pytest
import requests
from pymongo import MongoClient

import supa
from permissions import canonical

DB = MongoClient(os.environ["MONGO_URL"])[os.environ.get("KKT_TEST_DB", "kkt_test")]
PW = os.environ.get("TEST_PASSWORD") or os.environ["DEMO_PASSWORD"]
STAFF = [
    "admin@kkt.in",
    "accounts@kkt.in",
    "employee@kkt.in",
    "marketing@kkt.in",
    "projectadmin@kkt.in",
    "sales@kkt.in",
    "siteengineer@kkt.in",
]
PARENT_PERMS = {
    "booking": ("sales.booking.view", "sales.agreement.view"),
    "ticket": ("service.ticket.view",),
    "milestone": ("construction.photo.view", "construction.update.view", "construction.stage.view"),
    "co_applicant": ("sales.customer.view",),
    "company": (),
    "legacy_kind": (),  # unmapped parent: today's company rule
}
ST = {}


def _login(email):
    r = requests.post(f"{ST['base']}/api/auth/login", json={"email": email, "password": PW})
    assert r.status_code == 200, (email, r.text)
    h = {"Authorization": f"Bearer {r.json()['access_token']}"}
    me = requests.get(f"{ST['base']}/api/auth/me", headers=h).json()
    return h, me.get("user", me)


@pytest.fixture(scope="module")
def files(base_url):
    ST["base"] = base_url
    cid = DB.users.find_one({"email": "admin@kkt.in"})["company_id"]
    sgh = DB.projects.find_one({"name": "Shree Ganesh Heights"})["id"]
    other = DB.projects.find_one({"company_id": cid, "id": {"$ne": sgh}})
    bk = DB.bookings.find_one({"project_id": sgh})
    sr = DB.service_requests.find_one({"company_id": cid, "project_id": sgh})
    cust = DB.customers.find_one({"company_id": cid, "co_applicants.0": {"$exists": True}})
    rows = [
        ("booking", bk["id"], None),  # project comes from the booking
        ("ticket", sr["id"] if sr else "none", None if sr else sgh),
        ("milestone", "blk:1", sgh),
        ("milestone", "blk:2", other["id"] if other else None),  # outside the Project Admin's scope
        ("co_applicant", cust["co_applicants"][0]["id"] if cust else "none", None),
        ("company", None, None),
        ("legacy_kind", "x", None),
    ]
    made = []
    for et, eid, pid in rows:
        fid = f"t3vc-{uuid.uuid4().hex[:10]}"
        DB.files.insert_one(
            {
                "id": fid,
                "company_id": cid,
                "entity_type": et,
                "entity_id": eid,
                "project_id": pid,
                "kind": "document",
                "filename": "a.pdf",
                "content_type": "application/pdf",
                "size": 4,
                "storage_key": "erp/test/a.pdf",
                "variant_names": {},
                "is_active": True,
                "created_at": "2099-01-01T00:00:00+00:00",  # newest first in GET /files
            }
        )
        made.append({"id": fid, "entity_type": et, "project_id": pid if et != "booking" else sgh})
    yield made
    DB.files.delete_many({"id": {"$in": [m["id"] for m in made]}})


def _expected(me, f):
    if me.get("role_name") == "Super Admin":
        return True
    perms = {canonical(p) for p in PARENT_PERMS[f["entity_type"]]}
    if perms and not perms & set(me.get("permissions") or []):
        return False
    scope = me.get("project_scope") or []
    return not f["project_id"] or "*" in scope or f["project_id"] in scope


def test_matrix_every_kind_every_role(files):
    opened = refused = 0
    for email in STAFF:
        h, me = _login(email)
        for f in files:
            n_audit = DB.audit_logs.count_documents({"entity_id": f["id"]})
            for path in (f"/api/files/{f['id']}/url", f"/api/files/{f['id']}"):
                r = requests.get(f"{ST['base']}{path}", headers=h)
                if _expected(me, f):
                    assert r.status_code == 200, (email, f, path, r.text)  # REQ-743: rightful viewers still open
                    opened += 1
                else:
                    assert r.status_code == 403, (email, f, path, r.status_code)
                    assert r.json()["detail"] == "You don't have access to this file"
                    refused += 1
            if not _expected(me, f):
                assert (
                    DB.audit_logs.count_documents({"entity_id": f["id"]}) == n_audit
                )  # REQ-726: refusal writes nothing
    assert opened and refused, (opened, refused)


def test_project_admin_out_of_scope_refused(files):
    h, _ = _login("projectadmin@kkt.in")
    inside, outside = [f for f in files if f["entity_type"] == "milestone"]
    assert outside["project_id"], "the copy needs a second project"
    assert requests.get(f"{ST['base']}/api/files/{outside['id']}/url", headers=h).status_code == 403
    assert requests.get(f"{ST['base']}/api/files/{inside['id']}/url", headers=h).status_code == 200


def test_list_only_shows_viewable(files):
    for email in ("marketing@kkt.in", "projectadmin@kkt.in"):
        h, me = _login(email)
        r = requests.get(f"{ST['base']}/api/files", params={"limit": 200}, headers=h)
        assert r.status_code == 200
        ids = {x["id"] for x in r.json()["items"]}
        for f in files:
            assert (f["id"] in ids) == _expected(me, f), (email, f)


def test_switch_off_restores_company_rule(monkeypatch):
    import asyncio

    from services import file_access

    monkeypatch.setenv("KKT_FILE_ACCESS_RULE", "0")
    f = {"company_id": "c", "entity_type": "booking", "entity_id": "b", "project_id": "p"}
    assert asyncio.run(file_access.can_view({"company_id": "c", "permissions": set()}, f))
    monkeypatch.setenv("KKT_FILE_ACCESS_RULE", "1")
    assert not asyncio.run(file_access.can_view({"company_id": "c", "permissions": set()}, f))


def test_folder_guard_both_ways(monkeypatch):
    monkeypatch.setattr(supa, "CROSS_READS", {})
    for env, own, other in (("prod", "prod", "preview"), ("preview", "preview", "prod")):
        monkeypatch.setattr(supa, "env_name", lambda e=env: e)
        supa.own_folder(f"{own}/x/a.pdf")
        with pytest.raises(supa.WrongFolder):  # write / overwrite / delete into the other folder: refused
            supa.own_folder(f"{other}/x/a.pdf")
        with pytest.raises(supa.WrongFolder):
            asyncio_run(supa.delete("kkt-media", [f"{other}/x/a.pdf"]))
        supa.own_folder(f"{other}/x/a.pdf", write=False)  # a read of an existing record: allowed, counted
        supa.own_folder(f"{other}/x/a.pdf", write=False)
        assert supa.CROSS_READS[f"{other}/x/a.pdf"] == 2
    assert set(supa.CROSS_READS) == {"preview/x/a.pdf", "prod/x/a.pdf"}


def test_prod_sim_emergent_store_record_from_before_routing_still_opens(monkeypatch, base_url, admin_headers, files):
    """Live files made before Supabase routing sit on the Emergent store (key without "sb:"). The folder guard is
    Supabase-only, so it never sees them; reads go by the key prefix, never by today's routing."""
    import storage

    calls = []
    monkeypatch.setattr(supa, "env_name", lambda: "prod")
    monkeypatch.setattr(supa, "routing_on", lambda: True)
    monkeypatch.setattr(supa, "own_folder", lambda *a, **k: calls.append(a))
    monkeypatch.setattr(storage, "_iter_stream", lambda p, chunk=0: iter([b"ok"]))
    assert list(storage.iter_object("erp/uploads/old.pdf")) == [b"ok"] and calls == []
    f = next(x for x in files if x["entity_type"] == "booking")  # storage_key "erp/test/a.pdf" = Emergent store
    r = requests.get(f"{base_url}/api/files/{f['id']}/url", headers=admin_headers)
    assert r.status_code == 200 and r.json()["url"]


def asyncio_run(coro):
    import asyncio

    return asyncio.run(coro)
