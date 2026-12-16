# ruff: noqa: F403, F405 — shared helpers come from _b3 by design
from _b3 import *

def test_request_happy_and_bad_inputs():
    ph = phone()
    c = httpx.get(f"{BASE}/auth/staff/company", params={"code": "kk0001"}, headers=H()); assert c.status_code == 200 and c.json()["company_name"] == "KKT Constructions"
    r = request("kk0001", "tscheck-b3 req", ph, GOOD_PIN); assert r.status_code == 201, r.text
    assert r.json()["message"] == "Request sent to KKT Constructions. You can sign in once your Owner or Super Admin approves it."
    assert "This company code does not exist" in request("ZZ9999", "tscheck-b3 x", phone(), GOOD_PIN).text
    p2 = phone()
    for bad in ["111111", "123456", "654321", p2[-6:]]:
        r = request(CODE, "tscheck-b3 x", p2, bad); assert r.status_code == 422 and "Choose a harder PIN" in r.text, (bad, r.text)
    r = request(CODE, "tscheck-b3 x", p2, GOOD_PIN, GOOD_PIN2); assert "PINs do not match" in r.text, r.text
    r = request(CODE, "tscheck-b3 x", "9876500042", GOOD_PIN); assert "This phone already has a login here. Sign in instead." in r.text, r.text
    r = request(CODE, "tscheck-b3 x", ph, GOOD_PIN); assert "Your request is already waiting for approval" in r.text, r.text

def test_ip_rate_limit():
    h = H(); codes = []
    for i in range(6):
        r = request(CODE, "tscheck-b3 rl", phone(), "111111", hdr=h); codes.append(r.status_code)
    assert codes[-1] == 429 and "Too many requests — try again later" in r.text, (codes, r.text)
