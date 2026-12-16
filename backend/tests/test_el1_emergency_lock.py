"""EL1 REQ-1370…1385 (JRN-807…810, 812): the Emergency Lock, through the API. The module always leaves KKT unlocked and
without codes (it would otherwise poison every later test in the worker)."""

import io
import os
import random
import time

import pytest
import requests
from PIL import Image
from pymongo import MongoClient

from services import staff_auth as S
from tests.conftest import BASE, TEST_DB, TEST_PASSWORD, session_token
from tests.test_b3_staff import _approved

API = f"{BASE}/api"
DB = MongoClient(os.environ["MONGO_URL"])[TEST_DB]
LOCK, UNLOCK = "482915", "7391046285"
pytestmark = pytest.mark.load_sensitive  # ELT: the module fixture keeps KKT locked/epoch-bumped across tests


def _ip():
    c = f"10.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 254)}"
    return {"X-Forwarded-For": f"{c}, 172.69.59.121, 34.149.9.106"}


def _staff(pin, code="", phone="", hdr=None):
    return requests.post(
        f"{API}/auth/staff/login", json={"code": code, "phone": phone, "pin": pin}, headers=hdr or _ip(), timeout=30
    )


def _role():
    return DB.roles.find_one({"name": "Accounts"}, {"id": 1})["id"]


def _clean(home):
    for c in ("el_codes", "el_tries", "el_blocks", "el_state"):
        DB[c].delete_many({"company_id": home})


@pytest.fixture(scope="module")
def el():
    owner = {
        "Authorization": f"Bearer {session_token(os.environ['OWNER_BOOTSTRAP_EMAIL'].strip().lower(), os.environ['OWNER_BOOTSTRAP_PASSWORD'])}"
    }
    home = DB.companies.find_one({"company_code": "KK0001"})["id"]
    _clean(home)
    epochs = {
        u["id"]: u.get("session_epoch") for u in DB.users.find({"company_id": home}, {"id": 1, "session_epoch": 1})
    }
    yield {"owner": owner, "home": home}
    # hermetic: a lock ends every KKT session; give later tests in this worker their cached sessions back
    for uid, ep in epochs.items():
        DB.users.update_one(
            {"id": uid}, {"$set": {"session_epoch": ep}} if ep is not None else {"$unset": {"session_epoch": 1}}
        )
    DB.refresh_tokens.update_many(
        {"reason": "locked"}, {"$set": {"revoked": False}, "$unset": {"reason": 1, "revoked_at": 1}}
    )
    if DB.companies.find_one({"id": home}).get("status") == "Locked":
        DB.el_state.delete_many({"company_id": home})
        DB.el_blocks.delete_many({"company_id": home})
        _staff(UNLOCK)
        if DB.companies.find_one({"id": home}).get("status") == "Locked":
            DB.companies.update_one({"id": home}, {"$set": {"status": "Active"}})
            time.sleep(6)  # every worker's 5-s refresh
    _clean(home)


def test_codes_are_stored_only_as_hashes_and_bad_codes_refused(el):
    h, home = el["owner"], el["home"]
    pw = os.environ["OWNER_BOOTSTRAP_PASSWORD"]
    phone, pin, uid = _approved(h, _role())
    try:
        for lock in ("111111", "123456", pin):  # trivial, a run, a staff PIN
            r = requests.put(
                f"{API}/emergency-lock",
                json={"password": pw, "lock_code": lock, "unlock_code": UNLOCK},
                headers=h,
                timeout=60,
            )
            assert r.status_code == 422 and r.json()["detail"] == "Choose another lock code", r.text
        r = requests.put(
            f"{API}/emergency-lock",
            json={"password": "wrong-pw", "lock_code": LOCK, "unlock_code": UNLOCK},
            headers=h,
            timeout=60,
        )
        assert r.status_code == 403
        r = requests.put(
            f"{API}/emergency-lock",
            json={"password": pw, "lock_code": LOCK, "unlock_code": UNLOCK},
            headers=h,
            timeout=60,
        )
        assert r.status_code == 200, r.text
        row = DB.el_codes.find_one({"company_id": home}, {"_id": 0})
        assert LOCK not in str(row) and UNLOCK not in str(row) and row["lock"].startswith("$2"), row
        assert requests.get(f"{API}/emergency-lock", headers=h, timeout=30).json()["set"] is True
        r = requests.post(f"{API}/staff/users/{uid}/pin", json={"pin": LOCK}, headers=h, timeout=30)
        assert r.status_code == 422 and r.json()["detail"] == S.HARDER, r.text  # REQ-1372, never why
    finally:
        DB.users.delete_one({"id": uid})


def test_a_wrong_code_answers_exactly_like_a_wrong_pin(el):
    wrong_el = _staff("583920")
    wrong_pin = _staff("583920", "KK0001", "9000000001")
    ten = _staff("5839201746")
    for r in (wrong_el, wrong_pin, ten):
        assert r.status_code == 401, r.text
    strip = lambda r: (r.json()["code"], r.json()["detail"], r.json()["error"]["message"])  # noqa: E731
    assert strip(wrong_el) == strip(wrong_pin) == strip(ten)
    assert DB.companies.find_one({"id": el["home"]}).get("status") != "Locked"
    t0 = time.time()  # REQ-1382: every hidden try is a history row and an Owner alert (both written in the background)
    while time.time() - t0 < 5 and not (
        DB.audit_logs.find_one({"action": "el.try_refused"}) and DB.notifications.find_one({"kind": "emergency_lock"})
    ):
        time.sleep(0.2)
    assert DB.audit_logs.find_one({"action": "el.try_refused"}) and DB.notifications.find_one(
        {"kind": "emergency_lock", "company_id": el["home"]}
    )
    assert "583920" not in str(DB.audit_logs.find_one({"action": "el.try_refused"}))  # never the code


def test_lock_curtains_the_company_and_unlock_lifts_it(el):
    home = el["home"]
    other = DB.companies.find_one({"company_code": "TS7101"}, {"id": 1}) or {"id": "el-other-co"}  # TS7101 link
    DB.doc_verifications.insert_many([{"code": "ELKKT0001", "company_id": home, "doc_type": "Receipt", "number": "R-1", "date": "2026-12-01"},
                                      {"code": "ELOTH0001", "company_id": other["id"], "doc_type": "Receipt", "number": "R-2",
                                       "date": "2026-12-01"}])  # fmt: skip
    old = {"Authorization": f"Bearer {session_token('admin@kkt.in', TEST_PASSWORD)}"}
    counts = lambda: {c: (DB[c].count_documents({}), sum(x.get("amount") or 0 for x in DB[c].find({}, {"amount": 1})))  # noqa: E731
                      for c in ("bookings", "payments", "demands", "refunds", "customers", "leads")}  # fmt: skip
    before = counts()
    items = requests.get(f"{API}/public/projects", timeout=30).json().get("items", [])[:3]
    png = io.BytesIO()
    Image.new("RGB", (8, 8), (200, 10, 10)).save(png, "PNG")
    med = requests.post(
        f"{API}/cms/media", files={"file": ("el.png", png.getvalue(), "image/png")}, headers=old, timeout=60
    )
    assert med.status_code == 201, med.text
    pub = ["/public/site", "/public/projects", f"/public/media/{med.json()['id']}"]  # site + its CMS media
    pub += [f"/public/projects/{x['slug']}" for x in items]
    pub_before = {x: requests.get(f"{API}{x}", timeout=30).status_code for x in pub}
    try:
        r = _staff(LOCK)
        assert r.status_code == 409 and r.json()["code"] == "LOCKED", r.text
        t0, seen = time.time(), None
        while time.time() - t0 < 6:  # Q-317: every worker within 6 s
            seen = [requests.get(f"{API}/auth/me", headers=old, timeout=30).status_code for _ in range(6)]
            if set(seen) == {409}:
                break
            time.sleep(0.3)
        assert set(seen) == {409}, seen
        r = requests.post(
            f"{API}/auth/login", json={"email": "admin@kkt.in", "password": TEST_PASSWORD}, headers=_ip(), timeout=30
        )
        assert r.status_code == 409, r.text
        assert requests.get(f"{API}/portal/config", timeout=30).status_code == 404
        acc = DB.portal_accounts.find_one({"company_id": home, "login_phone": {"$nin": [None, ""]}}, {"login_phone": 1})
        if acc:  # a locked company's portal login answers as not found
            pl = requests.post(f"{API}/portal/auth/login", json={"phone": acc["login_phone"], "password": "Wrong-pw-1"},
                               headers=_ip(), timeout=30)  # fmt: skip
            assert pl.status_code == 404, pl.text
        assert {x: requests.get(f"{API}{x}", timeout=30).status_code for x in pub} == pub_before  # site + CMS media
        assert pub_before["/public/site"] == pub_before[pub[2]] == 200
        assert requests.get(f"{API}/public/verify/ELKKT0001", timeout=30).json()["valid"] is False
        assert (
            requests.get(f"{API}/public/verify/ELOTH0001", timeout=30).json()["valid"] is True
        )  # another company's link
        assert DB.audit_logs.find_one({"action": "el.locked"}), "history row"
        r = _staff(UNLOCK)
        assert r.status_code == 200 and r.json() == {"unlocked": True}, r.text
        t0 = time.time()
        while time.time() - t0 < 6 and DB.companies.find_one({"id": home}).get("status") == "Locked":
            time.sleep(0.2)
        time.sleep(6)
        assert requests.get(f"{API}/auth/me", headers=old, timeout=30).status_code == 401  # sessions stay ended
        assert (
            requests.post(
                f"{API}/auth/login",
                json={"email": "admin@kkt.in", "password": TEST_PASSWORD},
                headers=_ip(),
                timeout=30,
            ).status_code
            == 200
        )
        assert counts() == before  # REQ-1384: DB counts and money totals identical after lock → unlock
    finally:
        DB.doc_verifications.delete_many({"code": {"$in": ["ELKKT0001", "ELOTH0001"]}})
        DB.cms_media.delete_one({"id": med.json()["id"]})


def test_five_wrong_tries_block_the_device_and_the_company_throttle(el):
    from datetime import UTC, datetime, timedelta

    home, dev = el["home"], _ip()
    for _ in range(5):
        assert _staff("583921", hdr=dev).status_code == 401
    assert _staff(LOCK, hdr=dev).status_code == 401  # REQ-1380: the right code is refused on the blocked device
    assert DB.companies.find_one({"id": home}).get("status") != "Locked"
    until = datetime.fromisoformat(DB.el_blocks.find_one({"company_id": home})["until"])
    assert abs(until - datetime.now(UTC) - timedelta(minutes=60)) < timedelta(minutes=1)  # blocked for 60 min
    fresh = {
        "Authorization": f"Bearer {session_token(os.environ['OWNER_BOOTSTRAP_EMAIL'].strip().lower(), os.environ['OWNER_BOOTSTRAP_PASSWORD'])}"
    }
    phone, _pin, uid = _approved(fresh, _role())  # the lock in the test before ended the module's owner session
    try:
        assert _staff(LOCK, "KK0001", phone).status_code == 409  # a real phone's failed PIN is checked against the code
        assert _staff(UNLOCK).json() == {"unlocked": True}
        now = time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime())
        DB.el_tries.insert_many([{"company_id": home, "device": "", "hidden": False, "at": now} for _ in range(30)])
        assert _staff("583922").status_code == 401  # the 31st+ wrong try → 1 per minute for 60 min
        assert DB.el_state.find_one({"company_id": home})["slow_until"] > now
        n = DB.el_tries.count_documents({"company_id": home, "hidden": False})
        assert _staff(LOCK, "KK0001", phone).status_code == 401  # throttled: the real-phone path skips the EL check
        assert DB.companies.find_one({"id": home}).get("status") != "Locked"
        assert DB.el_tries.count_documents({"company_id": home, "hidden": False}) == n + 1  # it still counts, silently
    finally:
        DB.users.delete_one({"id": uid})
    r = _staff(LOCK)  # the hidden path at 1 per minute still locks from a fresh device
    assert r.status_code == 409, r.text
    assert _staff(UNLOCK).status_code == 401  # within the same minute: refused like a wrong PIN
    DB.el_state.delete_many({"company_id": home})
    assert _staff(UNLOCK).json() == {"unlocked": True}


def test_another_company_has_no_el_route_and_digits_are_a_wrong_pin(el):
    from tests.test_mc2_company import _create, _h

    _, out = _create()
    assert requests.get(f"{API}/emergency-lock", headers=_h(out["access_token"]), timeout=30).status_code == 404
    for pin in (LOCK, UNLOCK):
        r = _staff(pin, out["company_code"])
        assert r.status_code == 401 and r.json()["code"] == "INVALID_CREDENTIALS"
