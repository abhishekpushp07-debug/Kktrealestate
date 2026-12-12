"""B3 (REQ-931…972, Q-176…182, JRN-510…526): company code, staff request → approval → phone + PIN sign-in, PIN set / reset /
change, lock / unlock, Owner / Super Admin powers, history rows, PIN privacy, the approval race."""

import json
import os
import random
import re
import threading
import time

import pytest
import requests
from pymongo import MongoClient

from services import staff_auth as S
from tests.conftest import BASE, TEST_DB, TEST_PASSWORD, session_token

API = f"{BASE}/api"
DB = MongoClient(os.environ["MONGO_URL"])[TEST_DB]
HASH = re.compile(r"\$2[aby]\$|pin_hash", re.I)
CODE = "KK0001"


def _h(email, pw=TEST_PASSWORD):
    return {"Authorization": f"Bearer {session_token(email, pw)}"}


def _phone():
    while True:
        p = f"9{random.randint(100000000, 999999999)}"
        if not DB.users.find_one({"$or": [{"phone": p}, {"pin_phone": p}]}) and not DB.staff_requests.find_one(
            {"phone": p}
        ):
            return p


def _pin():
    while S.pin_problem(p := f"{random.randint(0, 999999):06d}"):
        pass
    return p


def _ip():
    """The ingress chain as preview sees it: <client>, <Cloudflare edge>, <Google LB> (TRUSTED_PROXY_HOPS = 2)."""
    c = f"10.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 254)}"
    return {"X-Forwarded-For": f"{c}, 172.69.59.121, 34.149.9.106"}


def _request(name, phone, pin, code=CODE, confirm=None):
    return requests.post(f"{API}/auth/staff/request", headers=_ip(),
                         json={"code": code, "name": name, "phone": phone, "pin": pin, "confirm_pin": confirm or pin})  # fmt: skip


def _login(phone, pin, code=CODE):
    return requests.post(f"{API}/auth/staff/login", json={"code": code, "phone": phone, "pin": pin})


def _req_id(phone):
    return DB.staff_requests.find_one({"phone": phone, "status": "pending"})["id"]


@pytest.fixture(scope="module")
def owner():
    return _h(os.environ["OWNER_BOOTSTRAP_EMAIL"].strip().lower(), os.environ["OWNER_BOOTSTRAP_PASSWORD"])


@pytest.fixture(scope="module")
def sa():
    return _h("tscheck.b3sa@kkt.in")


@pytest.fixture(scope="module")
def fin2_role():
    return DB.roles.find_one({"name": "tscheck-b3 FIN-2 only"})["id"]


@pytest.fixture(scope="module", autouse=True)
def code_set(owner):
    r = requests.get(f"{API}/staff/company-code", headers=owner).json()
    if r["code"] != CODE:
        assert requests.put(f"{API}/staff/company-code", json={"digits": "0001", "confirm": True}, headers=owner).ok


def _approved(owner, role, name="tscheck-b3 Staff"):
    phone, pin = _phone(), _pin()
    assert _request(name, phone, pin).status_code == 201
    r = requests.post(f"{API}/staff/requests/{_req_id(phone)}/approve", json={"role_id": role}, headers=owner)
    assert r.status_code == 200, r.text
    return phone, pin, r.json()["user_id"]


def test_prefix_and_pin_rules():
    assert [S.code_prefix(n) for n in ("KKT Constructions", "A K Builders", "1st Homes")] == ["KK", "AK", "ST"]
    for bad in ("111111", "123456", "654321", "890123", "121212", "123123", "500022"):
        assert S.pin_problem(bad, "9876500022") == S.HARDER, bad
    assert S.pin_problem("482917", "9876500022") is None and S.pin_problem("48291", None)
    assert S.norm_phone("+91 98765 00022") == "9876500022" and S.norm_phone("1234567890") is None


def test_company_code_set_check_unique_and_change(owner):
    assert requests.get(f"{API}/staff/company-code/check", params={"digits": "552"}, headers=owner).status_code == 422
    DB.companies.insert_one({"id": "tscheck-b3-other-co", "name": "tscheck Other Co", "company_code": "KK7777"})
    try:
        r = requests.get(f"{API}/staff/company-code/check", params={"digits": "7777"}, headers=owner).json()
        assert r == {"code": "KK7777", "available": False}
        r = requests.put(f"{API}/staff/company-code", json={"digits": "7777", "confirm": True}, headers=owner)
        assert r.status_code == 409 and r.json()["detail"] == "Already taken — try other digits"
        assert (
            requests.get(f"{API}/auth/staff/company", params={"code": "kk7777"}).json()["company_name"]
            == "tscheck Other Co"
        )
    finally:
        DB.companies.delete_one({"id": "tscheck-b3-other-co"})
    r = requests.put(f"{API}/staff/company-code", json={"digits": "7781"}, headers=owner)
    assert r.status_code == 409 and "old code stops working" in r.json()["detail"]  # REQ-936 asks first
    assert requests.put(f"{API}/staff/company-code", json={"digits": "7781", "confirm": True}, headers=owner).ok
    try:
        assert requests.get(f"{API}/auth/staff/company", params={"code": CODE}).json()["detail"] == S.NO_CODE
        assert _request("tscheck-b3 Old code", _phone(), _pin(), CODE).json()["detail"] == S.NO_CODE
        assert requests.get(f"{API}/auth/staff/company", params={"code": "kk7781"}).ok
    finally:
        assert requests.put(f"{API}/staff/company-code", json={"digits": "0001", "confirm": True}, headers=owner).ok
    rows = list(DB.audit_logs.find({"action": {"$in": ["company.code_set", "company.code_change"]}}))
    assert rows and not any("pin" in json.dumps(r.get("after"), default=str).lower() for r in rows)


def test_bad_requests(owner, fin2_role):
    phone, pin = _phone(), _pin()
    assert _request("tscheck-b3 X", phone, pin, "ZZ0000").json()["detail"] == S.NO_CODE
    for bad in ("111111", "123456", phone[-6:]):
        assert _request("tscheck-b3 X", phone, bad).json()["detail"] == "Choose a harder PIN"
    assert _request("tscheck-b3 X", phone, pin, confirm=_pin()).json()["detail"] == "PINs do not match"
    taken = DB.users.find_one({"email": "tscheck.b3email@kkt.in"})["phone"]
    assert (
        _request("tscheck-b3 X", taken, pin).json()["detail"] == "This phone already has a login here. Sign in instead."
    )
    assert _request("tscheck-b3 X", phone, pin).status_code == 201
    assert _request("tscheck-b3 X", phone, pin).json()["detail"] == "Your request is already waiting for approval"
    ip = _ip() | {"X-Rate-Limit-Bypass": "off"}
    codes = [requests.post(f"{API}/auth/staff/request", headers=ip, json={"code": CODE, "name": "tscheck-b3 Flood",
             "phone": _phone(), "pin": pin, "confirm_pin": pin}).status_code for _ in range(6)]  # fmt: skip
    assert codes[:5] == [201] * 5 and codes[5] == 429, codes


def test_request_pending_approve_role_and_reject(owner, fin2_role):
    phone, pin = _phone(), _pin()
    r = _request("tscheck-b3 Asha", phone, pin.lower())
    assert r.json()["message"].startswith("Request sent to KKT Constructions.")
    assert _login(phone, pin).json()["detail"] == "Waiting for approval by your Owner or Super Admin"
    rid = _req_id(phone)
    assert "pin_hash" not in json.dumps(requests.get(f"{API}/staff/requests", headers=owner).json())
    assert (
        requests.post(f"{API}/staff/requests/{rid}/approve", json={}, headers=owner).status_code == 422
    )  # needs a role
    admin = DB.users.find_one({"email": os.environ["OWNER_BOOTSTRAP_EMAIL"].strip().lower()})
    assert DB.notifications.find_one({"user_id": admin["id"], "entity_id": rid})  # the bell
    assert requests.post(f"{API}/staff/requests/{rid}/approve", json={"role_id": fin2_role}, headers=owner).ok
    assert "pin_hash" not in DB.staff_requests.find_one({"id": rid})
    r = _login(phone, pin)
    assert r.status_code == 200, r.text
    h = {"Authorization": f"Bearer {r.json()['access_token']}"}
    assert requests.post(f"{API}/powerful/fin/FIN-2", json={"filters": {}}, headers=h, timeout=120).status_code == 200
    assert requests.post(f"{API}/powerful/fin/FIN-1", json={"filters": {}}, headers=h, timeout=120).status_code == 403
    p2, pin2 = _phone(), _pin()
    _request("tscheck-b3 Not staff", p2, pin2)
    rid2 = _req_id(p2)
    assert requests.post(f"{API}/staff/requests/{rid2}/reject", json={"reason": ""}, headers=owner).status_code == 422
    assert requests.post(f"{API}/staff/requests/{rid2}/reject", json={"reason": "Not our staff"}, headers=owner).ok
    assert _login(p2, pin2).json()["detail"] == "Your request was not approved: Not our staff"
    assert _login(p2, _pin()).json()["detail"] == S.WRONG  # a wrong PIN learns nothing


def test_wrong_pin_lock_and_unlock(owner, fin2_role):
    phone, pin, uid = _approved(owner, fin2_role, "tscheck-b3 Lock")
    wrong = [_login(phone, _pin()) for _ in range(5)]
    assert [w.json()["detail"] for w in wrong[:4]] == [S.WRONG] * 4 and wrong[4].json()["detail"] == S.LOCKED
    assert _login(phone, pin).json()["detail"] == S.LOCKED  # Q-176: the right PIN is refused while locked
    assert _login(phone, _pin()).status_code == 423
    accepted = DB.login_events.count_documents({"user_id": uid, "reason": "pin_wrong"}) + 1
    assert accepted <= 5
    assert requests.post(f"{API}/staff/users/{uid}/unlock", headers=owner).ok
    assert _login(phone, pin).status_code == 200
    acts = {r["action"] for r in DB.audit_logs.find({"entity_id": uid})}
    assert {"staff.locked", "staff.unlock", "staff.approve"} <= acts


def test_reset_pin_is_temporary_and_ends_sessions(owner, fin2_role):
    phone, pin, uid = _approved(owner, fin2_role, "tscheck-b3 Reset")
    rt = _login(phone, pin).json()["refresh_token"]
    r = requests.post(f"{API}/staff/users/{uid}/pin", json={"generate": True}, headers=owner)
    assert r.status_code == 200, r.text
    r = r.json()
    temp = r["pin"]
    assert r["temporary"] and not S.pin_problem(temp)
    assert requests.post(f"{API}/auth/refresh", json={"refresh_token": rt}).status_code == 401  # old session gone
    step = _login(phone, temp).json()
    assert step["pin_change_required"] and "access_token" not in step
    bad = requests.post(f"{API}/auth/staff/first-pin", json={"pin_token": step["pin_token"], "new_pin": "222222",
                        "confirm_pin": "222222"})  # fmt: skip
    assert bad.json()["detail"] == "Choose a harder PIN"
    new = _pin()
    ok = requests.post(
        f"{API}/auth/staff/first-pin", json={"pin_token": step["pin_token"], "new_pin": new, "confirm_pin": new}
    )
    assert ok.status_code == 200 and ok.json()["access_token"]
    assert _login(phone, new).status_code == 200 and _login(phone, temp).status_code == 401


def test_change_own_pin(owner, fin2_role):
    phone, pin, uid = _approved(owner, fin2_role, "tscheck-b3 Change")
    h = {"Authorization": f"Bearer {_login(phone, pin).json()['access_token']}"}
    new = _pin()
    r = requests.post(
        f"{API}/auth/staff/change-pin", json={"current_pin": _pin(), "new_pin": new, "confirm_pin": new}, headers=h
    )
    assert r.status_code == 400
    assert requests.post(f"{API}/auth/staff/change-pin", json={"current_pin": pin, "new_pin": new, "confirm_pin": new},
                         headers=h).ok  # fmt: skip
    assert _login(phone, pin).status_code == 401 and _login(phone, new).status_code == 200
    assert DB.audit_logs.find_one({"entity_id": uid, "action": "staff.pin_change"})


def test_who_may_approve_and_reset(owner, sa, fin2_role):
    acc = _h("accounts@kkt.in")
    sa2 = DB.users.find_one({"email": "tscheck.b3sa2@kkt.in"})
    own = DB.users.find_one({"email": os.environ["OWNER_BOOTSTRAP_EMAIL"].strip().lower()})
    rid = "nope"
    for m, path, body in (("get", "/staff/requests", None), ("get", "/staff/company-code", None),
                          ("put", "/staff/company-code", {"digits": "1234"}), ("post", f"/staff/requests/{rid}/approve",
                          {"role_id": fin2_role}), ("post", f"/staff/users/{sa2['id']}/pin", {"generate": True}),
                          ("post", f"/staff/users/{sa2['id']}/unlock", None), ("get", "/staff/pin-status", None)):  # fmt: skip
        assert getattr(requests, m)(f"{API}{path}", json=body, headers=acc).status_code == 403, path
    assert requests.post(f"{API}/staff/users/{sa2['id']}/pin", json={"generate": True}, headers=sa).status_code == 403
    assert requests.post(f"{API}/staff/users/{own['id']}/pin", json={"generate": True}, headers=sa).status_code == 403
    assert (
        requests.post(f"{API}/staff/users/{sa2['id']}/pin", json={"generate": True}, headers=owner).status_code == 200
    )
    assert requests.get(f"{API}/staff/requests", headers=sa).status_code == 200  # a Super Admin decides requests


def test_email_user_gets_a_pin_both_logins_same_access(owner):
    u = DB.users.find_one({"email": "tscheck.b3email@kkt.in"})
    pin = _pin()
    assert requests.post(f"{API}/staff/users/{u['id']}/pin", json={"pin": pin}, headers=owner).ok
    DB.users.update_one({"id": u["id"]}, {"$set": {"pin_temp": False}})
    a = _login(u["phone"], pin).json()
    b = requests.post(f"{API}/auth/login", json={"email": u["email"], "password": TEST_PASSWORD}).json()
    assert a["user"]["permissions"] == b["user"]["permissions"] and a["user"]["id"] == b["user"]["id"]
    assert "pin_hash" not in json.dumps(a) and "pin_hash" not in json.dumps(b)


def test_q182_two_approvers_one_login(owner, sa, fin2_role):
    for _ in range(20):
        phone, pin = _phone(), _pin()
        _request("tscheck-b3 Race", phone, pin)
        rid, out = _req_id(phone), []

        def go(h, rid=rid, out=out):
            out.append(requests.post(f"{API}/staff/requests/{rid}/approve", json={"role_id": fin2_role}, headers=h))

        ts = [threading.Thread(target=go, args=(h,)) for h in (owner, sa)]
        [t.start() for t in ts]
        [t.join() for t in ts]
        assert sorted(r.status_code for r in out) == [200, 409]
        assert next(r for r in out if r.status_code == 409).json()["detail"].startswith("Already decided by ")
        assert DB.users.count_documents({"pin_phone": phone}) == 1


def test_q180_company_scope(owner, fin2_role):
    other = {"id": "tscheck-b3-req-other", "company_id": "tscheck-other-company", "name": "tscheck-b3 Other",
             "phone": "9000000001", "status": "pending", "created_at": "2026-01-01T00:00:00+00:00"}  # fmt: skip
    DB.staff_requests.insert_one(dict(other))
    try:
        ids = {r["id"] for r in requests.get(f"{API}/staff/requests?status=all", headers=owner).json()["items"]}
        assert other["id"] not in ids
        assert requests.post(f"{API}/staff/requests/{other['id']}/approve", json={"role_id": fin2_role},
                             headers=owner).status_code == 404  # fmt: skip
    finally:
        DB.staff_requests.delete_one({"id": other["id"]})
    for u in DB.users.find({"login_kind": "phone", "staff_request_id": {"$exists": True}}):  # MC2: many companies
        assert u["company_id"] == DB.staff_requests.find_one({"id": u["staff_request_id"]})["company_id"]


def test_history_rows_plain_with_person_and_no_pin(owner, fin2_role):
    phone, pin, uid = _approved(owner, fin2_role, "tscheck-b3 History")
    _login(phone, _pin())
    _login(phone, pin)
    rows = requests.get(f"{API}/history", params={"people": uid, "limit": 50}, headers=owner).json()["items"]
    acts = {r["action"] for r in rows}
    assert {"Requested staff access", "Approved staff request", "Signed in", "Sign-in failed"} <= acts, acts
    assert any(r["person"]["phone"] == phone for r in rows)
    blob = json.dumps(rows) + json.dumps([requests.get(f"{API}/history/{r['id']}", headers=owner).json() for r in rows])
    assert pin not in blob and not HASH.search(blob)
    act = requests.get(f"{API}/history/people/{uid}/activity", headers=owner).json()
    assert act["last_sign_in"] and act["counts"]["today"]["total"] >= 4


def test_q177_no_pin_anywhere(owner, fin2_role):
    phone, pin, uid = _approved(owner, fin2_role, "tscheck-b3 Leak")
    tok = _login(phone, pin).json()
    h = {"Authorization": f"Bearer {tok['access_token']}"}
    blobs = [json.dumps(tok)]
    for path, hh in (("/auth/me", h), ("/auth/staff/me", h), (f"/users/{uid}", owner), ("/users?page_size=100", owner),
                     ("/staff/requests?status=all", owner), ("/staff/pin-status", owner), ("/settings/company", owner),
                     (f"/history?people={uid}", owner)):  # fmt: skip
        blobs.append(requests.get(f"{API}{path}", headers=hh).text)
    blob = "\n".join(blobs)
    assert pin not in blob and not HASH.search(blob)
    for r in DB.audit_logs.find({"$or": [{"entity_id": uid}, {"actor_id": uid}]}, {"_id": 0}):
        assert pin not in json.dumps(r, default=str) and not HASH.search(json.dumps(r, default=str))
    logs = "".join(
        open(p, errors="ignore").read()[-2_000_000:] for p in ("/tmp/kkt_test_backend.log",) if os.path.exists(p)
    )
    assert pin not in logs


def test_q178_staff_sign_in_p95(owner, fin2_role):
    phone, pin, _uid = _approved(owner, fin2_role, "tscheck-b3 Speed")
    ms = []
    for _ in range(30):
        t = time.perf_counter()
        assert _login(phone, pin).status_code == 200
        ms.append((time.perf_counter() - t) * 1000)
    p95 = sorted(ms)[int(0.95 * len(ms)) - 1]
    print(f"Q-178 staff sign-in p50 {sorted(ms)[14]:.0f} ms, p95 {p95:.0f} ms (n=30)")
    assert p95 <= 700


def test_r1_client_ip_ignores_client_supplied_entries():
    from types import SimpleNamespace

    from utils import client_ip

    def ip(xff):
        return client_ip(
            SimpleNamespace(headers={"x-forwarded-for": xff} if xff else {}, client=SimpleNamespace(host="10.64.128.6"))
        )

    real = "35.193.209.116, 172.69.59.121, 34.149.9.106"
    assert ip(real) == "35.193.209.116"
    assert ip("1.2.3.4, " + real) == "35.193.209.116" and ip("1.2.3.4, 5.6.7.8, " + real) == "35.193.209.116"
    assert ip("1.2.3.4") == "10.64.128.6" and ip(None) == "10.64.128.6"  # too short for our ingress → the TCP peer


def test_r1_fake_xff_cannot_dodge_the_request_limit():
    real = f"10.{random.randint(0, 255)}.{random.randint(0, 255)}.7, 172.69.59.121, 34.149.9.106"
    pin = _pin()
    codes = [requests.post(f"{API}/auth/staff/request", headers={"X-Rate-Limit-Bypass": "off",
             "X-Forwarded-For": f"9.9.9.{i}, {real}"}, json={"code": CODE, "name": "tscheck-b3 Spoof", "phone": _phone(),
             "pin": pin, "confirm_pin": pin}).status_code for i in range(6)]  # fmt: skip
    assert codes[:5] == [201] * 5 and codes[5] == 429, codes  # a new fake left entry each time is still one client


def test_r1_set_pin_and_change_pin_end_old_access_tokens(owner, fin2_role):
    phone, pin, uid = _approved(owner, fin2_role, "tscheck-b3 Epoch")
    old = {"Authorization": f"Bearer {_login(phone, pin).json()['access_token']}"}
    assert requests.get(f"{API}/auth/me", headers=old).status_code == 200
    new = _pin()
    r = requests.post(
        f"{API}/auth/staff/change-pin", json={"current_pin": pin, "new_pin": new, "confirm_pin": new}, headers=old
    )
    assert r.status_code == 200
    assert requests.get(f"{API}/auth/me", headers=old).json()["code"] == "SESSION_ENDED"  # every other session ended
    cur = {"Authorization": f"Bearer {r.json()['access_token']}"}
    assert requests.get(f"{API}/auth/me", headers=cur).status_code == 200  # this one goes on
    assert requests.post(f"{API}/staff/users/{uid}/pin", json={"generate": True}, headers=owner).ok
    assert requests.get(f"{API}/auth/me", headers=cur).json()["code"] == "SESSION_ENDED"  # Set PIN ends them at once
    email = requests.post(f"{API}/auth/login", json={"email": "accounts@kkt.in", "password": TEST_PASSWORD}).json()
    claims = __import__("jwt").decode(email["access_token"], options={"verify_signature": False})
    epoch = DB.users.find_one({"email": "accounts@kkt.in"}, {"_id": 0, "session_epoch": 1}).get("session_epoch") or 0
    assert claims.get("sep") == (epoch or None)  # b3t: the token carries the user's current epoch; absent only at 0


def test_r1_taken_code_in_any_case_with_a_second_company(owner):
    DB.companies.insert_one({"id": "tscheck-b3-second-co", "name": "tscheck Second Co", "company_code": "KK4242"})
    try:
        for digits in ("4242",):
            r = requests.get(f"{API}/staff/company-code/check", params={"digits": digits}, headers=owner).json()
            assert r["available"] is False
            assert requests.put(f"{API}/staff/company-code", json={"digits": digits, "confirm": True},
                                headers=owner).status_code == 409  # fmt: skip
        for code in ("KK4242", "kk4242", "Kk4242", " kK4242 "):
            assert (
                requests.get(f"{API}/auth/staff/company", params={"code": code}).json()["company_name"]
                == "tscheck Second Co"
            )
        assert _request("tscheck-b3 Second", _phone(), _pin(), "kk4242").json()["company_name"] == "tscheck Second Co"
        assert DB.staff_requests.find_one({"company_id": "tscheck-b3-second-co"})  # created with the code's company
    finally:
        DB.companies.delete_one({"id": "tscheck-b3-second-co"})
        DB.staff_requests.delete_many({"company_id": "tscheck-b3-second-co"})


def test_r1_super_admin_refused_set_pin_on_the_owner(sa):
    assert os.environ.get("OWNER_BOOTSTRAP_EMAIL")
    own = DB.users.find_one({"email": os.environ["OWNER_BOOTSTRAP_EMAIL"].strip().lower()})
    r = requests.post(f"{API}/staff/users/{own['id']}/pin", json={"generate": True}, headers=sa)
    assert r.status_code == 403 and r.json()["detail"] == "Only the Owner can set the Owner's PIN"
    r = requests.post(f"{API}/staff/users/{own['id']}/pin", json={"pin": _pin()}, headers=sa)
    assert r.status_code == 403
