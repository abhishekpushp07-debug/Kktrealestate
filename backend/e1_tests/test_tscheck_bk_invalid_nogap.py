from _cxbk import B, body, cust, free_flats, kkt, seq, ts7101  # noqa: F401
def test_invalid_then_valid_no_gap():
    c = ts7101(); fl = free_flats(c); assert len(fl) >= 2
    a = c.post("/bookings", json=body(c,"bk597",fl[0])); assert a.status_code==201, a.text
    bad = body(c,"bk597",fl[1]); bad.pop("customer_id")
    r = c.post("/bookings", json=bad); print(r.status_code, r.text[:200]); assert r.status_code in (400,422)
    b = c.post("/bookings", json=body(c,"bk597",fl[1])); assert b.status_code==201, b.text
    print(a.json()["booking_number"], b.json()["booking_number"])
    assert seq(b.json()["booking_number"])==seq(a.json()["booking_number"])+1
