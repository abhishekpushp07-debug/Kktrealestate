"""JRN-577: Platform Owner suspends B -> B refused, A and KKT fine; reactivate restores. Always leaves B Active."""
import httpx
from _mc3 import cli, cid, mint_platform, _post, B, DB


def test_suspend_and_reactivate_b():
    po = mint_platform()
    bcid = cid("TS7202")
    a, k, b = cli("A", True), cli("kkt", True), cli("B", True)
    assert b.get("/bookings").status_code == 200
    try:
        r = po.post(f"/platform/companies/{bcid}/suspend", json={"reason": "tscheck MC3 JRN-577"})
        assert r.status_code == 200, r.text[:300]
        assert b.get("/bookings").status_code in (401, 403)
        lg = _post("/auth/staff/login", {"code": B[0], "phone": B[1], "pin": B[2]})
        assert lg.status_code in (401, 403, 423), lg.status_code
        assert a.get("/bookings").status_code == 200
        assert k.get("/bookings").status_code == 200
    finally:
        rr = po.post(f"/platform/companies/{bcid}/reactivate")
    assert rr.status_code == 200, rr.text[:300]
    assert DB.companies.find_one({"id": bcid})["status"] == "Active"
    assert cli("B", True).get("/bookings").status_code == 200
