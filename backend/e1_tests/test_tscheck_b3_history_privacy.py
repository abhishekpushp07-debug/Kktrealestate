# ruff: noqa: F403, F405 — shared helpers come from _b3 by design
from _b3 import *
import re, time

def test_history_rows_and_no_pin_leak():
    sa = email_client("tscheck.b3sa@kkt.in")
    ph, uid = new_staff(sa, "hist")
    assert pin_login(CODE, ph, GOOD_PIN).status_code == 200
    for _ in range(5): pin_login(CODE, ph, "290471")
    sa.post(f"/staff/users/{uid}/unlock")
    r = sa.post(f"/staff/users/{uid}/pin", json={"pin": GOOD_PIN2}); assert r.status_code == 200 and "pin" not in r.json()
    act = sa.get("/history", params={"people": uid, "limit": 100}); assert act.status_code == 200
    assert sa.get(f"/history/people/{uid}/activity").status_code == 200
    body = act.text
    for w in ["Requested staff access", "Approved staff request", "Signed in", "Sign-in failed", "Locked after 5 wrong PINs", "Unlocked", "PIN reset"]:
        assert w in body, (w, body[:1500])
    acts = [x["action"] for x in act.json()["items"]]; assert all(x.get("person") for x in act.json()["items"])
    for t in [GOOD_PIN, GOOD_PIN2, "$2b$", "pin_hash"]:
        assert t not in body, t
    for path in ["/users?search=tscheck-b3", f"/users/{uid}", "/staff/requests?status=all", "/staff/pin-status"]:
        t = sa.get(path).text
        assert "$2b$" not in t and "pin_hash" not in t, path
    me = sa.get("/auth/me").json()["id"]
    h = sa.get("/history", params={"people": me, "limit": 100}).text
    assert "Company code changed" in h or "Company code set" in h, h[:500]
