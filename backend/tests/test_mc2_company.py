"""MC2 (REQ-1018…1041, Q-197…203): create a company (email code via the test sink, all-or-nothing, code race), the new
company's isolation + platform-only 403s, Owner PIN reset by email, the Platform console (suspend / reactivate / reset
Owner PIN, platform log, no business data), the sign-up switch off on a production-like boot, the sink refused there."""

import asyncio
import json
import os
import random
import re
import subprocess
import sys
import threading
import time

import pytest
import requests
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

from services import staff_auth as S
from tests.conftest import BASE, TEST_DB, session_token

API = f"{BASE}/api"
DB = MongoClient(os.environ["MONGO_URL"])[TEST_DB]
SINK = "@kkt-test.invalid"


def _ip():
    c = f"10.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 254)}"
    return {"X-Forwarded-For": f"{c}, 172.69.59.121, 34.149.9.106"}


def _pin(phone=None):
    while S.pin_problem(p := f"{random.randint(0, 999999):06d}", phone):
        pass
    return p


def _phone():
    while True:
        p = f"9{random.randint(100000000, 999999999)}"
        if not DB.users.find_one({"$or": [{"phone": p}, {"pin_phone": p}]}):
            return p


def _digits():
    while True:
        d = f"{random.randint(0, 9999):04d}"
        if not DB.companies.find_one({"company_code": f"TS{d}"}):
            return d


def _form(**kw):
    tag = random.randint(10**6, 10**7)
    phone = _phone()
    f = {"company_name": f"tscheck Co {tag}", "state": "Bihar", "full_name": f"Owner {tag}", "phone": phone,
         "email": f"owner{tag}{SINK}", "pin": (p := _pin(phone)), "pin_confirm": p, "digits": _digits()}  # fmt: skip
    return {**f, **kw}


def _sink_code(email):
    row = DB.test_email_sink.find_one({"to": email, "kind": "signup_code"}, sort=[("at", -1)])
    return re.search(r"<b>(\d{6})</b>", row["html"]).group(1)


def _create(**kw):
    f = _form(**kw)
    r = requests.post(f"{API}/signup/start", json=f, headers=_ip())
    assert r.status_code == 200, r.text
    v = requests.post(
        f"{API}/signup/verify", json={"request_id": r.json()["request_id"], "code": _sink_code(f["email"])}
    )
    assert v.status_code == 200, v.text
    return f, v.json()


def _h(tok):
    return {"Authorization": f"Bearer {tok}"}


def _owner_h():
    return _h(session_token(os.environ["OWNER_BOOTSTRAP_EMAIL"], os.environ["OWNER_BOOTSTRAP_PASSWORD"]))


def _cid(code):
    return DB.companies.find_one({"company_code": code})["id"]


def test_create_company_flow_isolated_and_platform_controls_refused():
    f, out = _create()
    code = out["company_code"]
    assert code == f"TS{f['digits']}" and out["user"]["is_company_owner"]
    h = _h(out["access_token"])
    me = requests.get(f"{API}/auth/me", headers=h).json()
    assert me["is_super_admin"] and not me["platform_company"] and not me["platform_owner"]
    for p in ("projects", "customers", "bookings", "payments", "notifications"):
        r = requests.get(f"{API}/{p}", headers=h)
        assert r.status_code == 200 and not r.json().get("items"), (p, r.text[:200])
    cid = _cid(code)
    roles = {r["name"] for r in DB.roles.find({"company_id": cid})}
    from permissions import SYSTEM_ROLES

    assert roles == set(SYSTEM_ROLES) and DB.payment_modes.count_documents({"company_id": cid}) == 6
    assert not DB.counters.find_one({"company_id": cid})  # numbering starts at each series' first number
    for p in ("admin/backups", "admin/ops", "admin/scope", "platform/companies", "platform/log"):
        assert requests.get(f"{API}/{p}", headers=h).status_code == 403, p
    for p in ("admin/backup/now", "admin/ops/storage/test", "media/switch-on", "admin/reseed"):
        assert requests.post(f"{API}/{p}", headers=h, json={}).status_code == 403, p
    pin = requests.post(f"{API}/auth/staff/login", json={"code": code, "phone": f["phone"], "pin": f["pin"]})
    assert pin.status_code == 200 and pin.json()["user"]["company_id"] == cid
    hist = requests.get(f"{API}/audit", headers=h).json()
    assert all(r.get("company_id") == cid for r in hist.get("items", []))


def test_wrong_code_five_times_expires_and_taken_email_refused():
    f = _form()
    rid = requests.post(f"{API}/signup/start", json=f, headers=_ip()).json()["request_id"]
    codes = [requests.post(f"{API}/signup/verify", json={"request_id": rid, "code": "000000"}).json()["code"]
             for _ in range(5)]  # fmt: skip
    assert codes == ["CODE_WRONG"] * 4 + ["CODE_EXPIRED"]
    r = requests.post(f"{API}/signup/verify", json={"request_id": rid, "code": _sink_code(f["email"])})
    assert r.status_code == 410 and r.json()["detail"] == "Code expired — start again"
    t = requests.post(f"{API}/signup/start", json=_form(email="admin@kkt.in"), headers=_ip())
    assert t.status_code == 409 and t.json()["detail"] == "This email already has a BillPe login. Use another email."
    k = requests.post(f"{API}/signup/start", json=_form(digits="0001", company_name="Kkt Copy"), headers=_ip())
    assert k.status_code == 409 and k.json()["code"] == "CODE_TAKEN"
    assert requests.get(f"{API}/signup/code", params={"name": "KKT", "digits": "0001"}).json()["available"] is False


def test_one_ip_three_companies_a_day():
    ip = _ip()
    for _ in range(3):
        f = _form()
        rid = requests.post(f"{API}/signup/start", json=f, headers=ip).json()["request_id"]
        assert requests.post(f"{API}/signup/verify", headers=ip,
                             json={"request_id": rid, "code": _sink_code(f["email"])}).status_code == 200  # fmt: skip
    r = requests.post(f"{API}/signup/start", json=_form(), headers=ip)
    assert r.status_code == 429 and r.json()["detail"] == "Too many new companies from this device today"


def test_code_race_exactly_one_wins_nothing_left_behind():
    """Q-199: two people, same digits, verify at the same moment → one company; the other is asked for other digits."""
    d = _digits()
    forms = [_form(digits=d, company_name=f"tscheck Race {i}") for i in range(2)]
    rids = [requests.post(f"{API}/signup/start", json=f, headers=_ip()).json()["request_id"] for f in forms]
    codes = [_sink_code(f["email"]) for f in forms]
    out, gate = [None, None], threading.Barrier(2)

    def go(i):
        gate.wait()
        out[i] = requests.post(f"{API}/signup/verify", json={"request_id": rids[i], "code": codes[i]})

    ts = [threading.Thread(target=go, args=(i,)) for i in range(2)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    st = sorted(r.status_code for r in out)
    assert st == [200, 409], [r.text[:200] for r in out]
    loser = out[[r.status_code for r in out].index(409)]
    assert loser.json()["detail"] == "Already taken — try other digits"
    assert DB.companies.count_documents({"company_code": f"TS{d}"}) == 1
    assert DB.users.count_documents({"email": {"$in": [f["email"] for f in forms]}}) == 1


FAULTS = ("company", "roles", "masters", "owner", "audit", "final")


@pytest.mark.parametrize("step", FAULTS)
def test_fault_at_each_step_leaves_nothing(step, monkeypatch):
    """Q-198: all-or-nothing — a failure at any step deletes every row of the half company and frees the code."""
    from core import company_scope as cs
    from services import company_signup as CS
    from services.immutable import GuardedDatabase

    name = f"kkt_mc2_fault_{os.getpid()}"

    async def run():
        raw = AsyncIOMotorClient(os.environ["MONGO_URL"])[name]
        sdb = cs.ScopedDatabase(GuardedDatabase(raw))
        await raw.companies.create_index("company_code", unique=True)

        async def audit(*a, **kw):
            await sdb.audit_logs.insert_one({"action": a[1], "company_id": kw.get("company_id")})

        monkeypatch.setattr(CS, "db", sdb)
        monkeypatch.setattr(CS, "write_audit", audit)
        monkeypatch.setitem(CS.FAULT, "at", step)
        req = {"company_name": "tscheck Fault", "state": "Bihar", "full_name": "F", "phone": "9876500000",
               "email": f"f{SINK}", "pin_hash": S.hash_pin("582913"), "code": "TS9999"}  # fmt: skip
        with pytest.raises(Exception) as e:
            await CS.create_company(req, "10.0.0.1")
        assert getattr(e.value, "detail", "") == CS.CREATE_FAILED
        left = {c: await raw[c].count_documents({}) for c in await raw.list_collection_names()}
        assert not any(n for c, n in left.items() if c not in ("platform_log",)), left
        monkeypatch.setitem(CS.FAULT, "at", None)
        owner = await CS.create_company(req, "10.0.0.1")  # the freed code is usable at once
        assert owner["company_id"] and await raw.companies.count_documents({"company_code": "TS9999"}) == 1
        await AsyncIOMotorClient(os.environ["MONGO_URL"]).drop_database(name)

    asyncio.run(run())


def test_owner_reset_by_email_single_use_and_same_answer():
    f, out = _create()
    code = out["company_code"]
    msg = "If this is the Owner's number, a link has been sent"
    before = DB.test_email_sink.count_documents({"kind": "owner_reset"})
    for phone in (_phone(), f["phone"]):
        r = requests.post(f"{API}/signup/owner-reset", json={"company_code": code, "phone": phone}, headers=_ip())
        assert r.json()["message"] == msg
    assert DB.test_email_sink.count_documents({"kind": "owner_reset"}) == before + 1  # only the real Owner's phone
    row = DB.test_email_sink.find_one({"kind": "owner_reset", "to": f["email"]}, sort=[("at", -1)])
    tok = re.search(r"t=([\w-]+)", row["html"]).group(1)
    new = _pin(f["phone"])
    ok = requests.post(f"{API}/signup/owner-reset/confirm", json={"token": tok, "pin": new, "pin_confirm": new})
    assert ok.status_code == 200
    assert requests.get(f"{API}/auth/me", headers=_h(out["access_token"])).status_code == 401  # sessions ended
    again = requests.post(f"{API}/signup/owner-reset/confirm", json={"token": tok, "pin": new, "pin_confirm": new})
    assert again.status_code == 410
    assert (
        requests.post(f"{API}/auth/staff/login", json={"code": code, "phone": f["phone"], "pin": new}).status_code
        == 200
    )
    assert DB.audit_logs.find_one({"company_id": _cid(code), "action": "staff.pin_reset_email"})


def test_platform_console_owner_only_suspend_reactivate_reset_pin():
    f, out = _create()
    code, cid = out["company_code"], _cid(out["company_code"])
    assert requests.get(f"{API}/platform/companies", headers=_h(session_token("admin@kkt.in", os.environ["TEST_PASSWORD"]))).status_code == 403  # fmt: skip
    po = _owner_h()
    lst = requests.get(f"{API}/platform/companies", headers=po, params={"q": code}).json()["items"]
    assert len(lst) == 1 and "•••" in lst[0]["owner_email"] and f["phone"] not in str(lst)
    home = [c for c in requests.get(f"{API}/platform/companies", headers=po).json()["items"] if c["is_home"]][0]
    assert requests.post(f"{API}/platform/companies/{home['id']}/suspend", headers=po, json={"reason": "never"}).status_code == 400  # fmt: skip
    h = _h(out["access_token"])
    assert requests.post(f"{API}/platform/companies/{cid}/suspend", headers=po, json={"reason": "test pause"}).status_code == 200  # fmt: skip
    r = requests.get(f"{API}/projects", headers=h)
    assert r.status_code == 401
    lg = requests.post(f"{API}/auth/staff/login", json={"code": code, "phone": f["phone"], "pin": f["pin"]})
    assert lg.status_code == 403 and lg.json()["detail"] == "This company is suspended — contact BillPe support"
    assert requests.post(f"{API}/platform/companies/{cid}/reactivate", headers=po).status_code == 200
    assert requests.post(f"{API}/auth/staff/login", json={"code": code, "phone": f["phone"], "pin": f["pin"]}).status_code == 200  # fmt: skip
    tp = requests.post(f"{API}/platform/companies/{cid}/reset-owner-pin", headers=po).json()["temp_pin"]
    t = requests.post(f"{API}/auth/staff/login", json={"code": code, "phone": f["phone"], "pin": tp}).json()
    assert t.get("pin_change_required")
    acts = {r["action"] for r in DB.audit_logs.find({"company_id": cid, "entity_type": "company"})}
    assert {"company.suspend", "company.reactivate", "staff.pin_reset_platform"} <= acts
    log = requests.get(f"{API}/platform/log", headers=po).json()["items"]
    assert {"company.suspend", "company.reactivate"} <= {r["action"] for r in log if r["company_id"] == cid}


def test_console_never_returns_business_data():
    """Q-201: the console's answers carry company-level facts only."""
    po = _owner_h()
    body = (
        requests.get(f"{API}/platform/companies", headers=po).text
        + requests.get(f"{API}/platform/log", headers=po).text
    )
    for k in (
        '"customer',
        '"booking',
        '"receipt',
        '"amount',
        '"pan"',
        '"aadhaar',
        '"storage_key',
        '"pin_hash',
        "@kkt.in",
    ):
        assert k not in body.lower(), k
    b = DB.bookings.find_one({}, {"booking_number": 1})
    assert not b or b["booking_number"] not in body


def test_sink_refused_on_production(monkeypatch):
    import supa
    from services import company_signup as CS

    monkeypatch.setattr(supa, "env_name", lambda: "prod")
    monkeypatch.setenv("COMPANY_SIGNUP_ENABLED", "preview")
    assert CS.enabled() is False
    monkeypatch.setenv("COMPANY_SIGNUP_ENABLED", "on")
    assert CS.enabled() is True
    with pytest.raises(Exception) as e:
        asyncio.run(CS.send_email(f"x{SINK}", "s", "<p>x</p>", "t"))
    assert getattr(e.value, "code", "") == "TEST_SINK_REFUSED"


def test_production_like_boot_has_signup_off():
    """Q-203: the shipped .env value boots a production host with sign-up off: no link, its APIs refuse."""
    port = 8019
    env = {**os.environ, "DB_NAME": TEST_DB, "ERP_PUBLIC_URL": "https://erp.billpe.example", "KKT_ROLE": "test",
           "BACKUP_ENABLED": "0", "DEMO_AUTO_REFRESH": "false", "KKT_STORAGE_GUARD": "1",
           "COMPANY_SIGNUP_ENABLED": "preview"}  # fmt: skip
    p = subprocess.Popen([sys.executable, "-m", "uvicorn", "server:app", "--host", "127.0.0.1", "--port", str(port),
                          "--log-level", "warning"], cwd=os.path.join(os.path.dirname(__file__), ".."), env=env,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)  # fmt: skip
    try:
        u = f"http://127.0.0.1:{port}/api"
        for _ in range(90):
            try:
                if requests.get(f"{u}/health", timeout=2).status_code == 200:
                    break
            except requests.exceptions.RequestException:
                time.sleep(1)
        assert requests.get(f"{u}/signup/meta").json() == {"enabled": False, "states": []}
        assert requests.post(f"{u}/signup/start", json=_form()).status_code == 404
        assert requests.get(f"{u}/signup/code", params={"name": "x", "digits": "1234"}).status_code == 404
        # off is checked before the body: an empty / malformed request is refused the same way (not a 422)
        assert requests.post(f"{u}/signup/start", json={}).status_code == 404
        assert requests.post(f"{u}/signup/verify", json={"x": 1}).status_code == 404
    finally:
        p.kill()


def test_sign_in_history_is_per_company():
    """Q-197 find: login_events carry company_id; each company's sign-in history / Global history shows only its own."""
    f, out = _create()
    uid = out["user"]["id"]
    requests.post(f"{API}/auth/staff/login", json={"code": out["company_code"], "phone": f["phone"], "pin": f["pin"]})
    adm = _h(session_token("admin@kkt.in", os.environ["TEST_PASSWORD"]))
    kkt = requests.get(f"{API}/audit-logs/login-events", headers=adm, params={"page_size": 200}).text
    assert uid not in kkt
    own = requests.get(f"{API}/audit-logs/login-events", headers=_h(out["access_token"])).json()["items"]
    assert (
        own
        and {r["user_id"] for r in own} <= {uid, None}
        and all(r["company_id"] == _cid(out["company_code"]) for r in own)
    )


def test_b3_inside_a_new_company():
    """REQ-1029: staff request with the new code → its Owner approves with its own role → phone + PIN sign-in."""
    f, out = _create()
    code, h = out["company_code"], _h(out["access_token"])
    phone = _phone()
    pin = _pin(phone)
    r = requests.post(f"{API}/auth/staff/request", headers=_ip(),
                      json={"code": code, "name": "tscheck Staff", "phone": phone, "pin": pin, "confirm_pin": pin})  # fmt: skip
    assert r.status_code == 201, r.text
    reqs = requests.get(f"{API}/staff/requests", headers=h, params={"status": "pending"}).json()["items"]
    assert [x["phone"] for x in reqs] == [phone]
    role = next(x for x in DB.roles.find({"company_id": _cid(code), "name": "Sales"}))
    ok = requests.post(f"{API}/staff/requests/{reqs[0]['id']}/approve", headers=h, json={"role_id": role["id"]})
    assert ok.status_code == 200, ok.text
    lg = requests.post(f"{API}/auth/staff/login", json={"code": code, "phone": phone, "pin": pin})
    assert lg.status_code == 200 and lg.json()["user"]["company_id"] == _cid(code)
    kkt = requests.get(f"{API}/staff/requests", headers=_h(session_token("admin@kkt.in", os.environ["TEST_PASSWORD"])),
                       params={"status": "pending"}).text  # fmt: skip
    assert phone not in kkt


def test_verify_returns_the_same_user_payload_as_staff_sign_in():
    """MC2-r1: the new Owner lands on Home — verify carries role + permissions exactly like /auth/staff/login."""
    f, out = _create()
    u = out["user"]
    assert u["role_name"] == "Super Admin" and u["is_super_admin"] and len(u["permissions"]) > 50
    lg = requests.post(
        f"{API}/auth/staff/login", json={"code": out["company_code"], "phone": f["phone"], "pin": f["pin"]}
    )
    s = lg.json()["user"]
    assert {k: s[k] for k in ("role_name", "role_names", "permissions", "is_super_admin", "company_id")} == {
        k: u[k] for k in ("role_name", "role_names", "permissions", "is_super_admin", "company_id")
    }


def test_mc2_history_rows_read_as_plain_words():
    f, out = _create()
    code, cid = out["company_code"], _cid(out["company_code"])
    requests.post(f"{API}/signup/owner-reset", json={"company_code": code, "phone": f["phone"]}, headers=_ip())
    row = DB.test_email_sink.find_one({"kind": "owner_reset", "to": f["email"]}, sort=[("at", -1)])
    tok = re.search(r"t=([\w-]+)", row["html"]).group(1)
    new = _pin(f["phone"])
    requests.post(f"{API}/signup/owner-reset/confirm", json={"token": tok, "pin": new, "pin_confirm": new})
    po = _owner_h()
    requests.post(f"{API}/platform/companies/{cid}/suspend", headers=po, json={"reason": "plain words check"})
    requests.post(f"{API}/platform/companies/{cid}/reactivate", headers=po)
    tp = requests.post(f"{API}/platform/companies/{cid}/reset-owner-pin", headers=po).json()["temp_pin"]
    t = requests.post(f"{API}/auth/staff/login", json={"code": code, "phone": f["phone"], "pin": tp}).json()
    newer = _pin(f["phone"])
    r = requests.post(
        f"{API}/auth/staff/first-pin", json={"pin_token": t["pin_token"], "new_pin": newer, "confirm_pin": newer}
    )
    assert r.status_code == 200, r.text
    tok2 = r.json()["access_token"]
    rows = requests.get(f"{API}/history", headers=_h(tok2), params={"page_size": 50}).json()["items"]
    acts = {r["action"]: r for r in rows}
    for label in ("Company created", "PIN reset by email", "Company suspended", "Company reactivated",
                  "PIN reset by BillPe platform"):  # fmt: skip
        assert label in acts, (label, sorted(acts))
        assert acts[label]["changes"], label
    assert not [a for a in acts if "_" in a or a.startswith("pin reset email")]


def _mint(env_extra, email):
    env = {**os.environ, "DB_NAME": TEST_DB, **env_extra}
    return subprocess.run([sys.executable, "tools/mint_test_session.py", "--email", email, "--minutes", "5",
                           "--reason", "pytest"], cwd=os.path.join(os.path.dirname(__file__), ".."), env=env,
                          capture_output=True, text=True, timeout=60)  # fmt: skip


def test_mint_test_session_refuses_on_production_like_host():
    before = DB.refresh_tokens.count_documents({"minted": True})
    r = _mint({"ERP_PUBLIC_URL": "https://erp.billpe.example"}, "admin@kkt.in")
    assert r.returncode == 2 and "REFUSED" in r.stdout
    assert DB.refresh_tokens.count_documents({"minted": True}) == before


def test_mint_test_session_on_preview_is_capped_and_audited():
    import json as _json

    r = _mint({}, "admin@kkt.in")
    assert r.returncode == 0, r.stdout + r.stderr
    out = _json.loads(r.stdout)
    ref = requests.post(f"{API}/auth/refresh", json={"refresh_token": out["kkt_rt"]})
    assert ref.status_code == 200 and ref.json()["user"]["email"] == "admin@kkt.in"
    row = DB.refresh_tokens.find_one(
        {"token_hash": __import__("hashlib").sha256(ref.json()["refresh_token"].encode()).hexdigest()}
    )
    assert row["expires_at"] <= out["expires_at"] and row["cap_at"] == out["expires_at"]  # rotation keeps the cap
    assert DB.audit_logs.find_one({"action": "session.minted", "entity_id": row["user_id"]})


def test_company_created_row_shows_code_and_state_in_list_and_detail():
    """MC2-r2: the company code is not a secret inside its own company ("company" is not a PAN)."""
    f, out = _create()
    h = _h(out["access_token"])
    rows = requests.get(f"{API}/history", headers=h, params={"page_size": 50}).json()["items"]
    row = next(r for r in rows if r["action"] == "Company created")
    want = {"Company code": out["company_code"], "State": "Bihar", "Owner": f["full_name"]}
    assert {c["label"]: c["new"] for c in row["changes"]} == want and row["record"]["label"] == f["company_name"]
    det = requests.get(f"{API}/history/{row['id']}", headers=h).json()
    assert {c["label"]: c["new"] for c in det["changes"]} == want and "masked" not in json.dumps(det).lower()


def test_real_secrets_stay_masked_in_history():
    from services.audit_diff import SENSITIVE, changed_fields

    for k in ("pan", "pan_number", "customer_pan", "aadhaar", "password", "pin_token", "otp", "bank_account_number"):
        assert SENSITIVE.search(k), k
    ch = changed_fields({}, {"pan": "ABCDE1234F", "company_code": "TS1234", "company_name": "X"})
    by = {c["field"]: c for c in ch}
    assert "ABCDE1234F" not in json.dumps(by["pan"]) and by["company_code"]["new"] == "TS1234"


def test_new_owner_has_kkt_super_admin_access_minus_platform_only():
    """MC2-r2: effective permissions of a new company's Owner == KKT Super Admin's minus the platform-only codes."""
    from services.platform import PLATFORM_PERMS

    f, out = _create()
    owner = set(requests.get(f"{API}/auth/me", headers=_h(out["access_token"])).json()["permissions"])
    kkt = set(requests.get(f"{API}/auth/me", headers=_h(session_token("admin@kkt.in", os.environ["TEST_PASSWORD"]))).json()["permissions"])  # fmt: skip
    from services.owner_app import HOME_ONLY  # OA1: the owner app is KKT only (REQ-1149)

    assert PLATFORM_PERMS <= kkt and HOME_ONLY <= kkt and owner == kkt - PLATFORM_PERMS - HOME_ONLY
    for code in ("audit.history.view", "audit.history.export", "users.staff.approve", "admin.settings.edit"):
        assert code not in kkt or code in owner, code
    h = _h(out["access_token"])
    for p in ("admin/start-fresh", "admin/story-marker"):
        assert requests.get(f"{API}/{p}", headers=h).status_code == 403, p
