"""Phase 3J helpers. Fixtures: tscheck-3j-* customers; bookings created here are cancelled by the test that made them."""
import datetime as dt, random, uuid
from conftest import login

SGH = "8e4ef80c-0ce8-4fe6-8c46-7b552afe0d8a"
YE = "414ae789-e1cb-446b-ae5f-68ea8d373a4b"   # scratch project left by earlier QA (1,250 sq ft flats, no plan)
P5_MODE = "b6a7dde1-e9f2-4826-983f-1c38b7f4279a"
NEFT = "f8f3f9ce-37f7-4b48-9803-1025f0c25ee8"
CLUB = "9a61a384-c32f-4af6-87b6-e3003ed9a01a"
TODAY = dt.date.today().isoformat()


def admin():
    return login("admin@kkt.in")


def cost_list(c, pid):
    r = c.get("/flat-cost", params={"project_id": pid}); assert r.status_code == 200, r.text
    return r.json()


def free_flat(c, pid, need_cost=None):
    items = [x for x in cost_list(c, pid)["items"] if x["status"] == "Available" and not x["locked"]]
    if need_cost is True: items = [x for x in items if x["cost"]]
    if need_cost is False: items = [x for x in items if not x["cost"]]
    assert items, f"no available flat in {pid}"
    return random.choice(items)


def customer(c, tag):
    r = c.post("/customers", json={"full_name": f"tscheck-3j-{tag}-{uuid.uuid4().hex[:5]}",
                                   "phone": "9" + str(random.randint(10**8, 10**9 - 1))})
    assert r.status_code in (200, 201), r.text
    return r.json()


def book(c, flat_id, tag, price):
    cu = customer(c, tag)
    r = c.post("/bookings", json={"flat_id": flat_id, "customer_id": cu["id"], "booking_date": TODAY, "price": price})
    assert r.status_code == 201, r.text
    return r.json()


def cancel(c, bid):
    r = c.post(f"/bookings/{bid}/cancel", json={"reason": "tscheck-3j cleanup", "refund": 0})
    assert r.status_code == 200, r.text


def find_booking(c, name, flat):
    r = c.get("/bookings", params={"search": name, "limit": 50}); assert r.status_code == 200
    for b in r.json()["items"]:
        if b["customer_name"] == name and b["flat_snapshot"]["flat_number"] == flat:
            return b
    raise AssertionError(f"booking {name} {flat} not found")
