"""JRN-338/339: owner prices an unpriced flat via PUT /flat-cost; Sales without flat-cost permission is refused."""
from _h3p import client, setup_world, ok


def test_flat_price_owner_ok_sales_refused():
    c = client()
    w = setup_world(c, stage_plan=False)
    fid = w["towers"]["Olive"]["flats"][0]
    assert not ok(c.get(f"/flat-cost/{fid}"))["ready"]
    s = client("sales@kkt.in")
    r = s.put(f"/flat-cost/{fid}", json={"flat": {"mode": "fixed", "amount": 9000000}})
    assert r.status_code == 403, r.text
    v = ok(c.put(f"/flat-cost/{fid}", json={"flat": {"mode": "fixed", "amount": 9000000}}))
    assert v["ready"] and v["totals"]["flat"] == 9000000
