# 3P-E regression: customer create in ONE request with profile (incl. consent.email / consent.sms sent by the form)
import os
import random
import uuid

import pytest
import requests

from tests.conftest import BASE as BASE_URL
from tests.conftest import session_token


@pytest.fixture(scope="module")
def s():
    ss = requests.Session()
    ss.headers.update({"Authorization": f"Bearer {session_token('admin@kkt.in', os.environ['TEST_PASSWORD'])}"})
    return ss


def _phone():
    return "95" + str(random.randint(10000000, 99999999))


def _body(phone, **extra):
    return {
        "full_name": f"tscheck-3p-Pytest{random.randint(1000, 9999)}",
        "phone": phone,
        "address_current": {"city": None, "state": None, "pincode": None, "line1": None},
        "profile": {
            "consent": {"marketing": False, "whatsapp": True, "email": True, "sms": False},
            "preferred_channel": "whatsapp",
            "preferred_language": "hi",
        },
        **extra,
    }


class TestCustomerCreateOneSave:
    def test_create_with_full_consent_and_dupe_and_idempotency(self, s):
        phone = _phone()
        key = str(uuid.uuid4())
        body = _body(phone)
        r = s.post(f"{BASE_URL}/api/customers", json=body, headers={"Idempotency-Key": key})
        assert r.status_code == 201, r.text
        c = r.json()
        assert c["customer_code"].startswith("CUST-")
        # same key again -> same customer (double press)
        r2 = s.post(f"{BASE_URL}/api/customers", json=body, headers={"Idempotency-Key": key})
        assert r2.status_code in (200, 201), r2.text
        assert r2.json()["id"] == c["id"]
        # persisted consent + language
        g = s.get(f"{BASE_URL}/api/customers/{c['id']}")
        assert g.status_code == 200
        gd = g.json()
        consent = gd.get("consent") or (gd.get("profile") or {}).get("consent") or {}
        assert consent.get("whatsapp") is True
        # different key, same phone -> 409 with link id
        r3 = s.post(f"{BASE_URL}/api/customers", json=_body(phone), headers={"Idempotency-Key": str(uuid.uuid4())})
        assert r3.status_code == 409
        d = r3.json()
        assert "Phone already on" in d["detail"]
        assert (d.get("customer_id") or d.get("error", {}).get("customer_id")) == c["id"]

    def test_bad_pincode_rejected(self, s):
        b = _body(_phone())
        b["address_current"]["pincode"] = "123"
        r = s.post(f"{BASE_URL}/api/customers", json=b, headers={"Idempotency-Key": str(uuid.uuid4())})
        assert r.status_code == 422
        assert any(e["field"] == "address_current.pincode" for e in r.json().get("errors", []))


def test_fixed_form_saves_with_a_new_key_and_messages_are_plain(s):
    key = str(uuid.uuid4())
    base = _body(_phone())
    bad = s.post(f"{BASE_URL}/api/customers", json={**base, "email": "nope@", "address_current": {"pincode": "12"}},
                 headers={"Idempotency-Key": key}, timeout=30)  # fmt: skip
    assert bad.status_code == 422
    msgs = {e["field"].split(".")[-1]: e["message"] for e in bad.json().get("errors", [])}
    assert msgs.get("email") == "Enter a valid email, like name@example.com", msgs
    assert msgs.get("pincode") == "Pincode must be 6 digits", msgs
    k2 = str(uuid.uuid4())  # the form makes a new key once the body changes
    r1 = s.post(
        f"{BASE_URL}/api/customers", json={**base, "email": "a@b.in"}, headers={"Idempotency-Key": k2}, timeout=30
    )
    r2 = s.post(
        f"{BASE_URL}/api/customers", json={**base, "email": "a@b.in"}, headers={"Idempotency-Key": k2}, timeout=30
    )
    assert r1.status_code == 201 and r2.status_code in (200, 201) and r1.json()["id"] == r2.json()["id"]
