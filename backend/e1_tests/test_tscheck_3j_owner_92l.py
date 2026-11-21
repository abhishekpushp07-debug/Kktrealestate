from _h3j import YE, admin, free_flat, book, cancel  # noqa: F401

COST92 = {"flat": {"mode": "fixed", "amount": 8500000}, "parking": {"mode": "fixed", "amount": 500000},
          "maintenance": {"mode": "fixed", "amount": 200000}, "others": []}


def test_owner_92_lakh_example_and_threshold():
    c = admin(); f = free_flat(c, YE)
    assert c.put(f"/flat-cost/{f['id']}", json=COST92).status_code == 200
    p = c.post(f"/flat-cost/{f['id']}/price", json={"p5": 5000000}).json()
    assert c.post(f"/flat-cost/{f['id']}/price", json={"p5": 4700000}).json()["gst_account"]["percent"] == 1.0
    assert c.post(f"/flat-cost/{f['id']}/price", json={"p5": 4699999}).json()["gst_account"]["percent"] == 5.0
    b = book(c, f["id"], "92l", {"p5": 5000000})
    try:
        bp = c.get(f"/bookings/{b['id']}").json()["pricing"]["price"]
        for x in (p, bp):
            assert (x["total_before_gst"], x["account"], x["gst_account"]["amount"], x["total_agreement_value"], x["total_p5"], x["total_deal_value"]) \
                == (9200000, 4200000, 42000, 4242000, 5000000, 9242000), x
            assert x["gst_parking"]["amount"] == 0 and x["gst_maintenance"]["amount"] == 0
    finally:
        cancel(c, b["id"])
