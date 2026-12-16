# ruff: noqa: F403, F405 — shared helpers come from _b3 by design
from _b3 import *
import concurrent.futures as cf

def test_non_power_users_403():
    for em in ("accounts@kkt.in", "projectadmin@kkt.in"):
        c = email_client(em)
        assert c.get("/staff/requests").status_code == 403, em
        assert c.get("/staff/company-code").status_code == 403, em
        assert c.put("/staff/company-code", json={"digits": "0009", "confirm": True}).status_code == 403, em
        assert c.post("/staff/users/x/pin", json={"generate": True}).status_code == 403, em
        assert c.post("/staff/users/x/unlock").status_code == 403, em

def test_super_admin_cannot_set_other_super_admin_pin():
    sa = email_client("tscheck.b3sa@kkt.in"); sa2 = email_client("tscheck.b3sa2@kkt.in")
    uid2 = sa2.get("/auth/me").json()["id"]
    r = sa.post(f"/staff/users/{uid2}/pin", json={"generate": True}); assert r.status_code == 403, r.text
    adm = email_client("admin@kkt.in").get("/auth/me").json()["id"]
    r = sa.post(f"/staff/users/{adm}/pin", json={"generate": True}); assert r.status_code == 403, r.text

def test_race_two_approvals():
    sa = email_client("tscheck.b3sa@kkt.in"); sa2 = email_client("tscheck.b3sa2@kkt.in")
    ph = phone(); assert request(CODE, f"tscheck-b3 race {ph[-4:]}", ph, GOOD_PIN).status_code == 201
    rid = find_req(sa, ph)["id"]
    with cf.ThreadPoolExecutor(2) as ex:
        rs = list(ex.map(lambda c: c.post(f"/staff/requests/{rid}/approve", json={"role_id": ROLE}), [sa, sa2]))
    codes = sorted(r.status_code for r in rs); assert codes == [200, 409], [r.text for r in rs]
    loser = [r for r in rs if r.status_code == 409][0]; assert "Already decided by" in loser.text, loser.text
    users = [u for u in sa.get("/users", params={"search": ph, "include_inactive": True}).json()["items"] if u.get("phone") == ph]
    assert len(users) == 1
