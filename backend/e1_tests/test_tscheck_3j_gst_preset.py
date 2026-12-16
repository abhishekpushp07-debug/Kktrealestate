"""JRN-245: maintenance GST preset in Flat cost carries into the booking price. Uses the scratch YE project; switched back off."""
from _h3j import YE, admin, free_flat


def test_maintenance_gst_preset_carries_to_price():
    c = admin(); f = free_flat(c, YE)
    base = {"flat": {"mode": "fixed", "amount": 6000000}, "parking": {"mode": "fixed", "amount": 300000}, "others": []}
    try:
        r = c.put(f"/flat-cost/{f['id']}", json={**base, "maintenance": {"mode": "fixed", "amount": 100000, "gst_on": True, "gst_percent": 18}})
        assert r.status_code == 200, r.text
        p = c.post(f"/flat-cost/{f['id']}/price", json={"p5": 1000000}).json()
        g = p["gst_maintenance"]
        assert g["on"] is True and g["percent"] == 18.0 and g["amount"] == 18000, g
        r = c.put(f"/flat-cost/{f['id']}", json={**base, "maintenance": {"mode": "fixed", "amount": 100000}})
        assert r.status_code == 200, r.text
        q = c.post(f"/flat-cost/{f['id']}/price", json={"p5": 1000000}).json()
        assert q["gst_maintenance"]["on"] is False
        for k in ("agreement", "deal"):
            ka = [x for x in p if k in x and isinstance(p[x], (int, float))]
            assert ka, (k, list(p))
            assert p[ka[0]] - q[ka[0]] == 18000, (ka[0], p[ka[0]], q[ka[0]])
    finally:
        c.put(f"/flat-cost/{f['id']}", json={**base, "maintenance": {"mode": "fixed", "amount": 100000}})
