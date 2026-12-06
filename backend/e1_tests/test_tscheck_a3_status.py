"""A3 JRN-450..453: one-step any-to-any status, multi-select skip/undo, version skip, others' hold."""
import random, httpx
from conftest import login, BASE

TC = "21dca443-0913-4d8f-923f-c23959081b49"   # SGH Tower C (not the a3 fixture tower)
TB = "cabe48b7-d5fe-40ed-ae75-0ab01d693877"


def _avail(c, n):
    g = c.get(f"/blocks/{TC}/grid").json()
    fl = [f for x in g["floors"] for f in x.get("flats", []) if f and f["status"] == "Available"
          and f["allocation_category_code"] == "BUILDER" and not f.get("hold")]
    assert len(fl) >= n
    return random.sample(fl, n)


def _booked(c):
    g = c.get(f"/blocks/{TC}/grid").json()
    return [f for x in g["floors"] for f in x.get("flats", []) if f and f["status"] in ("Booked", "Sold")][0]


def _set(c, ids, status, **kw):
    r = c.post("/inventory/status", json={"flat_ids": ids, "status": status, **kw})
    return r


def test_one_step_chain_and_audit():
    c = login("admin@kkt.in")
    f = _avail(c, 1)[0]; fid = f["id"]
    try:
        r = _set(c, [fid], "Hold", hold_days=7, note="tscheck-a3-450 hold"); assert r.status_code == 200, r.text
        assert r.json()["summary"]["changed"] == 1
        h = c.get(f"/flats/{fid}").json(); assert h["status"] == "Hold" and h["hold"]["expires_at"]
        for st in ("Blocked", "Not for sale", "Available"):
            r = _set(c, [fid], st, reason=f"tscheck-a3-450 {st}"); assert r.status_code == 200, r.text
            assert r.json()["changed"][0]["to"] == st, r.text
        a = c.get(f"/audit-logs/entity/flat/{fid}").json()
        items = a.get("items", a) if isinstance(a, dict) else a
        acts = " ".join(str(x.get("action")) for x in items)
        for ev in ("flat.held", "flat.blocked"):
            assert ev in acts, acts[:400]
    finally:
        _set(c, [fid], "Available", reason="tscheck-a3 cleanup")
    assert c.get(f"/flats/{fid}").json()["status"] == "Available"


def test_hold_needs_reason():
    c = login("admin@kkt.in"); fid = _avail(c, 1)[0]["id"]
    r = _set(c, [fid], "Hold", hold_days=3); assert r.status_code == 422, r.text
    assert c.get(f"/flats/{fid}").json()["status"] == "Available"


def test_multi_skip_booked_undo_and_version():
    c = login("admin@kkt.in")
    fs = _avail(c, 3); bk = _booked(c); ids = [f["id"] for f in fs]
    before = {f["id"]: c.get(f"/flats/{f['id']}").json() for f in fs}
    vers = {fs[2]["id"]: before[fs[2]["id"]]["version"] - 1}   # stale version
    r = _set(c, ids + [bk["id"]], "Hold", hold_days=3, note="tscheck-a3-451 multi", versions=vers)
    assert r.status_code == 200, r.text
    j = r.json(); codes = {s["flat_id"]: s["code"] for s in j["skipped"]}
    assert j["summary"] == {"changed": 2, "skipped": 2}, j
    assert codes[bk["id"]] == "LOCKED" and codes[fs[2]["id"]] == "VERSION", codes
    assert c.get(f"/flats/{bk['id']}").json()["status"] == bk["status"]
    u = c.post("/inventory/status/undo", json={"token": j["undo_token"]}); assert u.status_code == 200, u.text
    assert set(u.json()["restored"]) == set(ids[:2])
    for i in ids:
        a = c.get(f"/flats/{i}").json(); assert a["status"] == "Available" and not a.get("hold"), a["status"]


def test_booked_never_changes():
    c = login("admin@kkt.in"); bk = _booked(c)
    for st in ("Available", "Blocked"):
        r = _set(c, [bk["id"]], st, reason="tscheck-a3-452 must skip")
        assert r.status_code in (200, 409, 422) and c.get(f"/flats/{bk['id']}").json()["status"] == bk["status"], r.text


def test_others_hold_needs_release_any():
    adm, sales = login("admin@kkt.in"), login("sales@kkt.in")
    me = sales.get("/bootstrap").json()["permissions"]
    assert "inventory.hold.release_any" not in me
    fid = _avail(adm, 1)[0]["id"]
    try:
        assert _set(adm, [fid], "Hold", hold_days=7, note="tscheck-a3-453 admin hold").status_code == 200
        r = _set(sales, [fid], "Available", reason="tscheck-a3-453 try")
        assert r.status_code in (200, 403), r.text
        if r.status_code == 200:
            assert r.json()["summary"]["changed"] == 0 and r.json()["skipped"][0]["code"] == "NOT_YOUR_HOLD", r.text
        assert adm.get(f"/flats/{fid}").json()["status"] == "Hold"
        r = _set(adm, [fid], "Available", reason="tscheck-a3-453 admin release")
        assert r.status_code == 200 and r.json()["summary"]["changed"] == 1, r.text
    finally:
        _set(adm, [fid], "Available", reason="tscheck-a3 cleanup")
    roles = adm.get("/roles").text
    assert "inventory.hold.release_any" in roles or "inventory.hold.release_any" in adm.get("/bootstrap").text
