"""JRN-555/556: create a company via API + refusal messages."""
import random, httpx
from _mc2 import BASE, A, post, company, sink_code, rand_phone, cli


def test_happy_create_and_signed_in():
    c = company()
    assert c["code"].startswith("TS") and len(c["code"]) == 6
    me = cli(c["token"]).get("/auth/me")
    assert me.status_code == 200 and me.json()["name"] == "tscheck Gamma Owner"


def test_taken_code_message():
    r = httpx.get(BASE + "/signup/code", params={"name": "tscheck Alpha", "digits": "4821"})
    assert r.status_code == 200 and r.json()["available"] is False, r.text


def _start(email, pin="730518", digits=None):
    digits = digits or str(random.randint(1000, 9999))
    return post("/signup/start", {"company_name": "tscheck Refuse", "state": "Bihar", "full_name": "tscheck Refuse",
                                  "phone": rand_phone(), "email": email, "pin": pin, "pin_confirm": pin,
                                  "digits": digits})


def test_email_already_has_login():
    r = _start(A["email"])
    assert r.status_code >= 400 and "already has a BillPe login" in r.text, r.text[:300]


def test_trivial_pin_refused():
    r = _start(f"tscheck.pin{random.randint(1000,99999)}@kkt-test.invalid", pin="123456")
    assert r.status_code >= 400, r.text[:300]


def test_five_wrong_codes_expire():
    email = f"tscheck.wrong{random.randint(1000,99999)}@kkt-test.invalid"
    r = _start(email)
    assert r.status_code == 200, r.text[:300]
    rid = r.json()["request_id"]
    real = sink_code(email)
    bad = "000000" if real != "000000" else "111111"
    last = None
    for _ in range(5):
        last = post("/signup/verify", {"request_id": rid, "code": bad})
        assert last.status_code >= 400
    after = post("/signup/verify", {"request_id": rid, "code": real})  # correct code no longer works
    assert after.status_code >= 400 and "Code expired" in after.text, (last.text[:200], after.text[:200])
