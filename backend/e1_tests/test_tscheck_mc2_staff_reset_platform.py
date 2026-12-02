"""JRN-559 staff join; JRN-561 owner PIN reset by email; JRN-562..564 platform console access (non-platform = 403)."""
import random, datetime as dt, httpx, pytest
from _mc2 import BASE, A, post, company, cli, staff_login, sink_reset_token, rand_phone, DB
import json, os
from _mc2 import CACHE

PW = "Kkt@12345"


def kkt():
    r = post("/auth/login", {"email": "admin@kkt.in", "password": PW})
    return cli(r.json()["access_token"])


def test_staff_join_new_company():
    c = company(); g = cli(c["token"])
    phone = rand_phone(); name = f"tscheck-mc2 staff {random.randint(1000,9999)}"
    r = post("/auth/staff/request", {"code": c["code"], "name": name, "phone": phone, "pin": "593017", "confirm_pin": "593017"})
    assert r.status_code in (200, 201), r.text[:300]
    reqs = g.get("/staff/requests").json()["items"]
    mine = [x for x in reqs if x.get("name") == name]
    assert mine, reqs
    assert name not in kkt().get("/staff/requests").text
    role = [x for x in g.get("/roles").json()["items"] if x["name"] != "Super Admin"][0]
    ap = g.post(f"/staff/requests/{mine[0]['id']}/approve", json={"role_id": role["id"], "project_scope": []})
    assert ap.status_code == 200, ap.text[:300]
    lg = staff_login(c["code"], phone, "593017")
    assert lg.status_code == 200, lg.text[:300]


def test_owner_reset_by_email():
    c = company()
    t0 = dt.datetime.now(dt.timezone.utc).isoformat()
    t0d = dt.datetime.now(dt.timezone.utc)
    r = post("/signup/owner-reset", {"company_code": c["code"], "phone": c["phone"]})
    assert r.status_code == 200
    neutral = r.json()
    wrong = post("/signup/owner-reset", {"company_code": c["code"], "phone": rand_phone()})
    assert wrong.status_code == 200 and wrong.json() == neutral
    tok = sink_reset_token(c["email"], after=t0d) or sink_reset_token(c["email"], after=t0)
    assert tok, "no reset link in sink"
    old = cli(c["token"])
    new_pin = "846203" if c["pin"] != "846203" else "730518"
    ok = post("/signup/owner-reset/confirm", {"token": tok, "pin": new_pin, "pin_confirm": new_pin})
    assert ok.status_code == 200, ok.text[:300]
    again = post("/signup/owner-reset/confirm", {"token": tok, "pin": "730518", "pin_confirm": "730518"})
    assert again.status_code >= 400  # single use
    assert old.get("/auth/me").status_code == 401  # old session ended
    assert staff_login(c["code"], c["phone"], c["pin"]).status_code >= 400
    lg = staff_login(c["code"], c["phone"], new_pin)
    assert lg.status_code == 200, lg.text[:200]
    cache = json.load(open(CACHE)); cache["pin"] = new_pin; json.dump(cache, open(CACHE, "w"))
    h = cli(lg.json()["access_token"]).get("/history")
    acts = [x.get("action") for x in h.json()["items"]]
    assert "PIN reset by email" in acts, acts[:8]


def test_platform_console_refused_for_non_platform():
    assert kkt().get("/platform/companies").status_code == 403
    assert cli(company()["token"]).get("/platform/companies").status_code == 403
    r = post("/auth/staff/login", {"code": A["code"], "phone": A["phone"], "pin": A["pin"]})
    assert cli(r.json()["access_token"]).post("/platform/companies/x/suspend", json={"reason": "tscheck"}).status_code == 403
