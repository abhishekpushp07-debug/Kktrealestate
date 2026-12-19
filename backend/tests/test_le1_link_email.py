"""phase-le1 (REQ-1805…1811): link a phone with company code + EMAIL + PIN; the phone body is unchanged; one refusal for
every wrong part; one PIN lock across both paths; 422 for both / neither; the card + history carry the identifier."""

import os
import random
import statistics
import time
import uuid

import pytest
import requests
from pymongo import MongoClient

from services.staff_auth import hash_pin
from tests.test_a3_status import API

PIN = "472913"
V1 = f"{API}/owner-app/v1/link"


@pytest.fixture(scope="module")
def mongo():
    return MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]


def _ip():
    return f"10.{random.randint(70, 250)}.{random.randint(0, 255)}.{random.randint(1, 254)}"


def _link(body):
    h = {"X-Forwarded-For": f"{_ip()}, 10.0.0.1, 10.0.0.2"}  # a fresh client IP each time: the per-IP limit never bites
    return requests.post(V1, json=body, headers=h, timeout=30)


def _body(**kw):
    return {"pin": PIN, "device_id": f"dev-le1-{uuid.uuid4().hex[:12]}", "device_name": "LE1 phone"} | kw


@pytest.fixture(scope="module")
def people(mongo):
    home = mongo.companies.find_one({"company_code": "KK0001"}, {"_id": 0})
    other = mongo.companies.find_one({"company_code": {"$ne": "KK0001"}, "is_active": {"$ne": False}}, {"_id": 0})
    sa = mongo.users.find_one({"company_id": home["id"], "email": "tscheck.b3sa@kkt.in"}, {"_id": 0})
    sales = mongo.roles.find_one({"company_id": home["id"], "name": "Sales"}, {"_id": 0, "id": 1})["id"]
    tag, made = uuid.uuid4().hex[:6], {}
    for k, role, pin in (("boss", None, True), ("nopin", None, False), ("sales", sales, True)):
        doc = {**sa, "id": str(uuid.uuid4()), "name": f"tscheck le1 {k}", "email": f"tscheck.le1{k}.{tag}@kkt.in",
               "phone": f"98{random.randint(10**7, 10**8 - 1)}", "pin_failed": 0, "pin_locked_until": None, "pin_temp": False}  # fmt: skip
        doc.pop("pin_hash", None)
        if pin:
            doc |= {"pin_hash": hash_pin(PIN), "pin_phone": doc["phone"]}
        if role:
            doc |= {"role_id": role, "role_ids": [role]}
        mongo.users.insert_one(doc)
        made[k] = doc
    yield {"home": home, "other": other, **made}
    ids = [u["id"] for u in made.values()]
    mongo.users.delete_many({"id": {"$in": ids}})
    mongo.owner_app_links.delete_many({"user_id": {"$in": ids}})


def _reset(mongo, u):
    mongo.users.update_one(
        {"id": u["id"]}, {"$set": {"pin_failed": 0, "pin_locked_until": None}, "$unset": {"pin_fail_since": 1}}
    )


def _history(mongo, link_id):
    for _ in range(40):
        rows = list(mongo.audit_logs.find({"entity_type": "owner_app_link", "entity_id": link_id}, {"_id": 0}))
        if rows:
            return rows
        time.sleep(0.25)
    return []


def test_email_link_is_pending_and_card_and_history_carry_the_email(people, mongo, admin_headers):
    boss = people["boss"]
    email = "  " + boss["email"].upper().replace("TSCHECK", "TsCheck") + " "  # JRN-1177: mixed case, with spaces
    r = _link(_body(company_code=people["home"]["company_code"].lower(), email=email))
    assert r.status_code == 200, r.text
    assert r.json()["state"] == "pending" and r.json()["poll_secret"]
    row = mongo.owner_app_links.find_one({"user_id": boss["id"], "status": "pending"}, {"_id": 0})
    assert row["identified_by"] == "email" and row["identifier"] == boss["email"]
    card = requests.get(f"{API}/owner-app/admin/links", headers=admin_headers, timeout=30).json()["pending"]
    mine = next(x for x in card if x["id"] == row["id"])
    assert (mine["person"], mine["identifier"], mine["identified_by"], mine["device_name"]) == (
        boss["name"], boss["email"], "email", "LE1 phone")  # fmt: skip
    hist = _history(mongo, row["id"])
    assert hist and hist[0]["after"]["identifier"] == boss["email"] and hist[0]["after"]["identified_by"] == "email"
    assert PIN not in str(hist) and PIN not in str(row)
    # approve (the Owner's click, here straight in the test DB) → the poll gets the key once
    mongo.owner_app_links.update_one({"id": row["id"]}, {"$set": {"status": "approved"}})
    got = requests.get(V1, headers={"Authorization": f"Bearer {r.json()['poll_secret']}"}, timeout=30)
    assert got.status_code == 200 and got.json()["state"] == "approved" and got.json()["token"]


def test_phone_body_works_as_before(people, mongo):
    boss = people["boss"]
    r = _link(_body(company_code=people["home"]["company_code"], phone=boss["phone"]))  # JRN-1180: the APK v2 body
    assert r.status_code == 200 and r.json()["state"] == "pending", r.text
    row = mongo.owner_app_links.find_one({"user_id": boss["id"], "status": "pending"}, {"_id": 0})
    assert row["identified_by"] == "phone" and row["identifier"] == f"{boss['phone'][:2]}••••••{boss['phone'][-2:]}"
    other = _link(_body(company_code=people["other"]["company_code"], phone=boss["phone"]))
    assert other.status_code == 404  # 12.2.3: another company's code on the phone body stays 404


def test_every_wrong_part_by_email_gets_one_refusal(people, mongo):
    code, boss = people["home"]["company_code"], people["boss"]
    cases = {
        "unknown email": lambda: _body(company_code=code, email=f"nobody.{uuid.uuid4().hex[:6]}@kkt.in"),
        "no PIN": lambda: _body(company_code=code, email=people["nopin"]["email"]),
        "wrong PIN": lambda: _body(company_code=code, email=boss["email"], pin="000000"),
        "other company": lambda: _body(company_code=people["other"]["company_code"], email=boss["email"]),
        "no right": lambda: _body(company_code=code, email=people["sales"]["email"]),
        "placeholder": lambda: _body(company_code=code, email=f"{boss['phone']}.x@phone-login.local"),
    }
    seen, ms = set(), {}
    for name, make in cases.items():
        ms[name] = []
        for _ in range(5):
            _reset(mongo, boss)
            t = time.perf_counter()
            r = _link(make())
            ms[name].append((time.perf_counter() - t) * 1000)
            seen.add((r.status_code, str({k: v for k, v in r.json().items() if k not in ("request_id", "error")}),
                      str({k: v for k, v in r.json()["error"].items() if k != "request_id"})))  # fmt: skip
    _reset(mongo, boss)
    assert len(seen) == 1 and next(iter(seen))[0] == 401, seen  # same status, same body bar request_id (Q-1709)
    assert "Company code, email or PIN is wrong" in next(iter(seen))[1]
    med = {k: statistics.median(v) for k, v in ms.items()}
    assert max(med.values()) - min(med.values()) < 300, med  # the 20-try ±150 ms matrix is the lab meter


def test_lock_is_shared_by_email_and_phone(people, mongo):
    code, boss = people["home"]["company_code"], people["boss"]
    _reset(mongo, boss)
    by_email = [_link(_body(company_code=code, email=boss["email"], pin="000000")).status_code for _ in range(3)]
    by_phone = [_link(_body(company_code=code, phone=boss["phone"], pin="000000")).status_code for _ in range(2)]
    assert by_email == [401, 401, 401] and by_phone == [401, 423], (by_email, by_phone)  # JRN-1179: the 5th locks
    for kw in ({"email": boss["email"]}, {"phone": boss["phone"]}):
        r = _link(_body(company_code=code, **kw))
        assert r.status_code == 423 and r.json()["code"] == "PIN_LOCKED", r.text  # the right PIN waits out the lock
    assert mongo.users.find_one({"id": boss["id"]})["pin_locked_until"]
    _reset(mongo, boss)


@pytest.mark.parametrize(
    "ids",
    [{"email": "a@kkt.in", "phone": "9876500000"}, {}, {"email": "", "phone": ""}, {"email": "  "}, {"phone": None}],
)
def test_both_or_neither_identifier_is_422(people, ids):
    r = _link(_body(company_code=people["home"]["company_code"], **ids))  # JRN-1181
    assert r.status_code == 422, r.text
    assert "email or your phone" in r.json()["detail"]
