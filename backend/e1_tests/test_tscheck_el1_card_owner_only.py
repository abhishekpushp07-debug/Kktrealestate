from _el import OWNER, TS, staff_client, admin_client


def test_owner_has_card_others_not():
    o = staff_client(OWNER)
    assert o.get("/auth/me").json().get("el_card") is True
    r = o.get("/emergency-lock"); assert r.status_code == 200 and "set" in r.json(), r.text
    a = admin_client()
    assert a.get("/auth/me").json().get("el_card") is False
    assert a.get("/emergency-lock").status_code in (403, 404)
    t = staff_client(TS)
    assert t.get("/auth/me").json().get("el_card") is False
    assert t.get("/emergency-lock").status_code == 404
