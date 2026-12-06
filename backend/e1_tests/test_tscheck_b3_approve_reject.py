# ruff: noqa: F403, F405 — shared helpers come from _b3 by design
from _b3 import *

def test_pending_approve_reject():
    sa = email_client("tscheck.b3sa@kkt.in")
    ph = phone()
    assert request(CODE, f"tscheck-b3 appr {ph[-4:]}", ph, GOOD_PIN).status_code == 201
    r = pin_login(CODE, ph, GOOD_PIN); assert r.status_code == 403 and "Waiting for approval by your Owner or Super Admin" in r.text, r.text
    r = pin_login(CODE, ph, GOOD_PIN2); assert "Company code, phone or PIN is wrong" in r.text  # wrong pin learns nothing
    req = find_req(sa, ph); assert req and "pin_hash" not in req
    assert sa.get("/staff/requests").json()["pending"] >= 1
    r = sa.post(f"/staff/requests/{req['id']}/approve", json={}); assert r.status_code == 422, r.text
    r = sa.post(f"/staff/requests/{req['id']}/approve", json={"role_id": ROLE}); assert r.status_code == 200, r.text
    lg = pin_login(CODE, ph, GOOD_PIN); assert lg.status_code == 200, lg.text
    u = tok_client(lg.json()["access_token"])
    f2 = u.post("/powerful/fin/FIN-2", json={"filters": {}}); f1 = u.post("/powerful/fin/FIN-1", json={"filters": {}})
    assert f2.status_code == 200 and f1.status_code == 403, (f2.status_code, f1.status_code, f1.text[:200])
    # reject
    ph2 = phone()
    assert request(CODE, f"tscheck-b3 rej {ph2[-4:]}", ph2, GOOD_PIN).status_code == 201
    req2 = find_req(sa, ph2)
    assert sa.post(f"/staff/requests/{req2['id']}/reject", json={"reason": ""}).status_code == 422
    assert sa.post(f"/staff/requests/{req2['id']}/reject", json={"reason": "Not our staff"}).status_code == 200
    r = pin_login(CODE, ph2, GOOD_PIN); assert "Your request was not approved: Not our staff" in r.text, r.text
