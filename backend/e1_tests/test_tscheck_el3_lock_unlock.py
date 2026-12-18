"""Lock from the PIN box ends KKT calls (409 LOCKED); unlock brings sign-in back, old sessions end, figures same."""
from _el import ensure_codes, admin_client, lock, unlock, staff


def test_lock_then_unlock():
    ensure_codes()
    a = admin_client()
    before = a.get("/bookings", params={"limit": 1}).json().get("total")
    lock()
    try:
        r = a.get("/auth/me")
        assert r.status_code == 409 and r.json().get("code") == "LOCKED", r.text
        w = staff("", "", "9999999991")  # one wrong 10-digit entry: answered like a wrong PIN, still locked
        assert w.status_code == 401
        assert a.get("/auth/me").status_code == 409
    finally:
        unlock()
    assert a.get("/auth/me").status_code in (401, 403), "old session should be ended"
    b = admin_client()
    assert b.get("/auth/me").status_code == 200
    assert b.get("/bookings", params={"limit": 1}).json().get("total") == before
