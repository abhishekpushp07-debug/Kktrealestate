from _h3j import YE, TODAY, admin, free_flat, customer  # noqa: F401

COST = {"flat": {"mode": "fixed", "amount": 8500000}, "parking": {"mode": "fixed", "amount": 500000},
        "maintenance": {"mode": "fixed", "amount": 200000}, "others": []}


def _flat(c):
    f = free_flat(c, YE); assert c.put(f"/flat-cost/{f['id']}", json=COST).status_code == 200; return f


def _count(c, fid):
    return c.get("/bookings", params={"search": "tscheck-3j-refuse", "limit": 200}).json()["items"]


def test_gst_switches_and_hand_set_rate():
    c = admin(); f = _flat(c)
    on = c.post(f"/flat-cost/{f['id']}/price", json={"p5": 5000000, "gst_parking": {"on": True}, "gst_maintenance": {"on": True}}).json()
    assert on["gst_parking"]["amount"] == 90000 and on["gst_maintenance"]["amount"] == 36000
    assert on["total_agreement_value"] == 4242000 + 126000 and on["total_deal_value"] == 9242000 + 126000
    s = c.post(f"/flat-cost/{f['id']}/price", json={"p5": 3000000, "gst_account_percent": 3}).json()
    assert s["gst_account"]["source"] == "set" and s["gst_account"]["percent"] == 3.0  # survives split change


def test_refusals_in_api():
    c = admin(); f = _flat(c)
    P = lambda body: c.post(f"/flat-cost/{f['id']}/price", json=body)
    r = P({"discount_total": 9000000, "p5": 0}); assert r.status_code == 422 and "discount" in r.text.lower()
    r = P({}); assert r.status_code == 422 and "Type the P5 mode amount (0 is allowed)" in r.text
    r = P({"p5": 9200000}); assert r.status_code == 422, r.text   # Account 0
    cu = customer(c, "refuse")
    base = {"flat_id": f["id"], "customer_id": cu["id"], "booking_date": TODAY}
    r = c.post("/bookings", json={**base, "price": {"p5": 9200000}}); assert r.status_code == 422, r.text
    r = c.post("/bookings", json={**base, "price": {"p5": 1000000, "discount_total": 100000}}); assert r.status_code == 422, r.text
    r = c.post("/bookings", json={**base, "price": {"p5": 5000000, "locked": {"flat_value": 8400000, "parking": 500000, "maintenance": 200000}}})
    assert r.status_code in (409, 422), r.text
    assert "The flat's cost changed" in r.text, r.text
    left = c.get("/bookings", params={"customer_id": cu["id"]}).json()["items"]
    assert left == [], "refused booking created rows"
    assert c.get(f"/flat-cost/{f['id']}").json()["status"] == "Available"
