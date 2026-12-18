"""A3 JRN-454/455: wizard grid with_unavailable; old PATCH /flats/{id}/status path."""
import random
from conftest import login

TB = "cabe48b7-d5fe-40ed-ae75-0ab01d693877"; TC = "21dca443-0913-4d8f-923f-c23959081b49"


def _flats(g):
    return [f for x in g["floors"] for f in x.get("flats", []) if f]


def test_with_unavailable_shows_holder():
    c = login("admin@kkt.in")
    plain = {f["flat_number"]: f for f in _flats(c.get(f"/blocks/{TB}/grid", params={"bookable_for": "BUILDER"}).json())}
    w = {f["flat_number"]: f for f in _flats(c.get(f"/blocks/{TB}/grid", params={"bookable_for": "BUILDER", "with_unavailable": "true"}).json())}
    for n, st in (("B-101", "Hold"), ("B-102", "Blocked"), ("B-201", "Not for sale")):
        assert n in w and w[n]["status"] == st and w[n].get("pickable") is False, (n, w.get(n))
    assert w["B-101"].get("holder") or w["B-101"].get("holder_user")
    assert not any(f["status"] in ("Booked", "Sold") for f in w.values())


def test_old_patch_status_path():
    c = login("admin@kkt.in")
    g = _flats(c.get(f"/blocks/{TC}/grid").json())
    f = random.choice([x for x in g if x["status"] == "Available" and x["allocation_category_code"] == "BUILDER"])
    try:
        r = c.patch(f"/flats/{f['id']}/status", json={"status": "Blocked", "reason": "tscheck-a3-455 old path"})
        assert r.status_code == 200, r.text
        assert c.get(f"/flats/{f['id']}").json()["status"] == "Blocked"
        r = c.patch(f"/flats/{f['id']}/status", json={"status": "Available", "reason": "tscheck-a3-455 back"})
        assert r.status_code == 200, r.text
    finally:
        c.post("/inventory/status", json={"flat_ids": [f["id"]], "status": "Available", "reason": "tscheck-a3 cleanup"})
    assert c.get(f"/flats/{f['id']}").json()["status"] == "Available"
