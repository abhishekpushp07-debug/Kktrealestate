from _el import TS, ensure_codes, lock, unlock, staff, staff_client, admin_client, _post
from conftest import _pw


def kkt_admin_login():
    return _post("/auth/login", {"email": "admin@kkt.in", "password": _pw()})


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
        # TS7101's 10-digit try must not have unlocked KKT: KKT is still locked
        r = kkt_admin_login()
        assert r.status_code == 409 and r.json().get("code") == "LOCKED", r.text
    finally:
        unlock()
    # ...and after KKT's own unlock, TS7101's 6-digit try did not re-lock it (EL files run one at a time: conftest)
    assert admin_client().get("/auth/me").status_code == 200
