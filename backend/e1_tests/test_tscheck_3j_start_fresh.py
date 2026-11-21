from _h3j import admin, login  # noqa: F401


def test_start_fresh_preview_admin_only_never_executed():
    c = admin()
    r = c.get("/admin/start-fresh"); assert r.status_code == 200, r.text
    j = r.json(); assert j["confirm_text"] == "DELETE ALL BOOKINGS" and j["counts"]["bookings"] > 0
    for who in ("accounts@kkt.in", "sales@kkt.in"):
        u = login(who)
        # deliberately wrong confirm text too, so even a broken role check cannot wipe data
        r = u.post("/admin/start-fresh", json={"confirm": "tscheck not confirmed", "reason": "tscheck-3j role check"})
        assert r.status_code == 403, (who, r.status_code, r.text[:200])
    r = c.post("/admin/start-fresh", json={"confirm": "DELETE ALL", "reason": "tscheck-3j wrong text"})
    assert r.status_code in (400, 409, 422), r.text[:200]
    assert c.get("/admin/start-fresh").json()["counts"]["bookings"] == j["counts"]["bookings"]
