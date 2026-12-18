from _el import ensure_codes, staff, admin_client


def test_wrong_lock_code_same_as_wrong_pin():
    ensure_codes()
    a = staff("", "", "590317")
    b = staff("TS7101", "9876571001", "590318")
    assert a.status_code == b.status_code == 401
    assert a.json()["detail"] == b.json()["detail"] and a.json()["code"] == b.json()["code"], (a.text, b.text)
    assert admin_client().get("/auth/me").status_code == 200  # not locked
