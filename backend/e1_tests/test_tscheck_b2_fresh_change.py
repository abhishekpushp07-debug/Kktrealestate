# ruff: noqa: F403, F405
from _b2 import *


def test_phone_change_appears_with_before_after_detail_around():
    c = client(OWNER)
    cu = new_customer(c, "fresh")
    newp = "9" + str(random.randint(100000000, 999999999))
    r = c.patch(f"/customers/{cu['id']}", json={"phone": newp})
    assert r.status_code == 200, r.text
    top = c.get("/history", params={"q": cu["full_name"], "limit": 5}).json()["items"][0]
    assert top["person"]["name"] == "tscheck Owner (B2)"
    assert top["record"]["id"] == cu["id"]
    ch = [x for x in top["changes"] if x["field"] == "phone"]
    assert ch and ch[0]["new"] and ch[0]["old"], top["changes"]
    d = c.get(f"/history/{top['id']}")
    assert d.status_code == 200
    a = c.get(f"/history/{top['id']}/around")
    assert a.status_code == 200
    body = a.json()
    items = body.get("items", body)
    assert all(i["person"]["id"] == top["person"]["id"] for i in items)
