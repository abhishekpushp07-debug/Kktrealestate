# ruff: noqa: F403, F405
from _b2 import *


def _story(c, q):
    r = c.get("/history", params={"q": q, "limit": 100, "archive": "true"})
    assert r.status_code == 200, r.text
    return r.json()["items"]


def test_booking_receipt_flat_search():
    c = client(OWNER)
    b = c.get("/bookings", params={"limit": 1}).json()
    b = (b.get("items") or b)[0]
    rows = _story(c, b["booking_number"])
    assert rows, "no history for booking"
    assert any(i["kind"] == "created" or "creat" in i["action"].lower() for i in rows), [i["action"] for i in rows]
    flat = c.get(f"/flats/{b['flat_id']}").json()
    assert _story(c, flat["flat_number"])
    pays = c.get("/payments", params={"limit": 5}).json()
    pays = pays.get("items") or pays
    rn = next(p["receipt_number"] for p in pays if p.get("receipt_number"))
    assert _story(c, rn), rn


def test_new_customer_story_in_order():
    c = client(OWNER)
    cu = new_customer(c, "story")
    c.patch(f"/customers/{cu['id']}", json={"city": "tscheck-city"})
    rows = _story(c, cu["full_name"])
    assert len(rows) >= 1
    assert rows[-1]["kind"] == "created", [i["action"] for i in rows]
    r = c.get("/history/record", params={"entity_type": "customer", "entity_id": cu["id"]})
    assert r.status_code == 200, r.text
