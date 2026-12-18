from _el import LOCK, UNLOCK, OWNER, staff_client, owner_pw


def test_trivial_refused_then_saved_no_digits():
    o = staff_client(OWNER)
    pw = owner_pw()
    for lk, ul in (("111111", UNLOCK), ("123456", UNLOCK), (LOCK, "1234567890")):
        r = o.put("/emergency-lock", json={"password": pw, "lock_code": lk, "unlock_code": ul})
        assert r.status_code == 422 and r.json()["code"] in ("BAD_LOCK_CODE", "BAD_UNLOCK_CODE"), r.text
    r = o.put("/emergency-lock", json={"password": "wrong-pw-x", "lock_code": LOCK, "unlock_code": UNLOCK})
    assert r.status_code == 403
    r = o.put("/emergency-lock", json={"password": pw, "lock_code": LOCK, "unlock_code": UNLOCK})
    assert r.status_code == 200 and r.json() == {"set": True}, r.text
    g = o.get("/emergency-lock")
    assert g.json()["set"] is True and LOCK not in g.text and UNLOCK not in g.text
