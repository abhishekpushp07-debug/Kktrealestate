from _el import TS, ensure_codes, lock, unlock, staff, staff_client, admin_client


def test_ts7101_unaffected_and_never_locks():
    ensure_codes()
    lock()
    try:
        t = staff_client(TS)
        assert t.get("/auth/me").status_code == 200
        assert t.get("/dashboard/home").status_code == 200
        for pin in ("482915", "7391046285"):
            r = staff("TS7101", "9876571999", pin)
            assert r.status_code == 401, r.text
        assert t.get("/auth/me").status_code == 200
    finally:
        unlock()
    # TS7101 tries with the codes must not have locked/unlocked KKT
    assert admin_client().get("/auth/me").status_code == 200
