"""Release 12.2.0: health, AGR1, UPL1 cap, TRF1 flat label (KKT read-only)."""
import os, httpx, pytest

B = "http://localhost:8001/api"


@pytest.fixture(scope="module")
def kh():
    r = httpx.post(f"{B}/auth/login", json={"email": "admin@kkt.in", "password": "Kkt@12345"})
    assert r.status_code == 200, r.text[:200]
    return {"Authorization": "Bearer " + r.json()["access_token"]}


def test_health_release():
    j = httpx.get(f"{B}/health").json()
    # build c2d7c225 was superseded by docs-only commit 20235af8 during the run; version is the contract
    assert j["version"] == "12.2.0" and j["build"] in ("c2d7c225", "20235af8"), j


def test_agr1_p5_first_actions(kh):
    j = httpx.get(f"{B}/bookings/ca638587-71f5-418e-8001-395935a4ca5d/actions", headers=kh).json()
    assert j["actions"]["agreement_signed"] == "Mark the agreement done on the Agreement desk, with the signed copy"


def test_agr1_non_p5_first_unchanged(kh):
    # BK-2627-3249: Active, billing_rule proportional (None), not marked signed -> allowed (None)
    bid = "03eeabea-3f08-4ac6-bfac-dbb59000eed2"
    bk = httpx.get(f"{B}/bookings/{bid}", headers=kh).json()
    bk = bk.get("booking", bk)
    assert bk.get("billing_rule") != "p5_first" and bk["status"] == "Active"
    j = httpx.get(f"{B}/bookings/{bid}/actions", headers=kh).json()
    assert j["actions"]["agreement_signed"] is None, j["actions"]


@pytest.mark.parametrize("num,flat", [("BK-2627-3380", "C-1103"), ("BK-2627-3381", "C-1202")])
def test_trf1_flat_label(kh, num, flat):
    items = httpx.get(f"{B}/bookings", params={"search": num}, headers=kh).json()["items"]
    b = next(x for x in items if x["booking_number"] == num)
    assert b["flat_snapshot"]["flat_number"] == flat, b["flat_snapshot"]
    d = httpx.get(f"{B}/bookings/{b['id']}", headers=kh).json()
    assert flat in str(d)
    f = httpx.get(f"{B}/flats/{b['flat_id']}", headers=kh)
    if f.status_code == 200:
        assert flat in f.text


def _put(size):
    url = f"{B}/owner-app/v1/sales/customers/x/kyc/uploads/y/parts/1"
    h = {"Authorization": "Bearer " + os.urandom(16).hex(), "Content-Type": "application/octet-stream"}
    return httpx.put(url, content=b"\0" * size, headers=h, timeout=60)


def test_upl1_5mb_reaches_auth():
    r = _put(5 * 1024 * 1024)
    assert r.status_code == 401, (r.status_code, r.text[:200])


def test_upl1_over_cap_413():
    r = _put(5 * 1024 * 1024 + 2048)
    assert r.status_code == 413 and "PAYLOAD_TOO_LARGE" in r.text, (r.status_code, r.text[:200])


def test_upl1_payments_3mb_413():
    h = {"Authorization": "Bearer " + os.urandom(16).hex(), "Content-Type": "application/json"}
    r = httpx.post(f"{B}/owner-app/v1/sales/payments", content=b"{" + b" " * (3 * 1024 * 1024) + b"}", headers=h, timeout=60)
    assert r.status_code == 413, (r.status_code, r.text[:200])
