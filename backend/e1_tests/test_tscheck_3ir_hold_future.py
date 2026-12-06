"""3IR JRN-237: Hold needs a future expiry; valid hold works and release restores Available."""
import datetime as dt
FLAT = "0f2a8829-c24d-462a-8d39-b444b216c465"


def _f(api):
    return api.get(f"/flats/{FLAT}").json()


def test_hold_rules(api):
    f = _f(api)
    assert f["status"] == "Available", f["status"]
    v = f.get("version")
    past = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=1)).isoformat()
    r = api.patch(f"/flats/{FLAT}/status", json={"status": "Hold", "reason": "tscheck-3ir", "version": v})
    assert r.status_code == 422, r.text[:200]
    r = api.patch(f"/flats/{FLAT}/status", json={"status": "Hold", "reason": "tscheck-3ir", "expires_at": past, "version": v})
    assert r.status_code == 422, (r.status_code, r.text[:200])
    print("past:", r.text[:200])
    assert _f(api)["status"] == "Available"
    fut = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=2)).isoformat()
    r = api.patch(f"/flats/{FLAT}/status", json={"status": "Hold", "reason": "tscheck-3ir", "expires_at": fut, "version": v})
    try:
        assert r.status_code == 200, (r.status_code, r.text[:300])
        assert _f(api)["status"] == "Hold"
    finally:
        f2 = _f(api)
        if f2["status"] == "Hold":
            r2 = api.patch(f"/flats/{FLAT}/status", json={"status": "Available", "reason": "tscheck-3ir release", "version": f2.get("version")})
            assert r2.status_code == 200, r2.text[:300]
    assert _f(api)["status"] == "Available"
