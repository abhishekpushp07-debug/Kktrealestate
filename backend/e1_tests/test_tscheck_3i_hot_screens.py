"""JRN-181: hot endpoints p95 <= 200 ms over 10 warm calls, and first call after a receipt <= 200 ms."""
import math
from _h3i import st, find_booking, post_cash, reverse


def _paths(api):
    b = find_booking(api, "Sanjay Jha", "A-301")
    projs = api.get("/projects").json()
    projs = projs["items"] if isinstance(projs, dict) else projs
    pid = projs[0]["id"]
    return b, [
        ("/home/bundle", {"period": "month"}), ("/home/bundle", {"period": "fy"}), ("/home/bundle", {"period": "today"}),
        ("/projects", {}), (f"/projects/{pid}", {}), (f"/bookings/{b['id']}", {}),
        (f"/customers/{b['customer_id']}/summary", {}), ("/demands/register", {}),
        (f"/blocks/{b['block_id']}/grid", {}), ("/catalogues", {}),
    ]


def test_hot_p95(api):
    _, paths = _paths(api)
    slow = []
    for p, q in paths:
        ts = []
        for _ in range(10):
            r = api.get(p, params=q); assert r.status_code == 200, (p, r.status_code)
            ts.append(st(r) if st(r) is not None else 9999)
        ts.sort(); p95 = ts[math.ceil(0.95 * len(ts)) - 1]
        if p95 > 200: slow.append((p, q, p95))
    assert not slow, slow


def test_first_call_after_receipt(api):
    b, paths = _paths(api)
    pay = post_cash(api, b["id"], 100, "3i-jrn181")
    try:
        slow = []
        for p, q in paths:
            r = api.get(p, params=q); assert r.status_code == 200
            if (st(r) or 9999) > 200: slow.append((p, q, st(r)))
        assert not slow, slow
    finally:
        reverse(api, pay["id"])
