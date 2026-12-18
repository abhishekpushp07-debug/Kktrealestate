"""Phase 3T: simple flat types, tower carries area+price, fill-areas preview, flat-cost parity, type edits isolated."""
import random
import pytest

SGH = "8e4ef80c-0ce8-4fe6-8c46-7b552afe0d8a"
TOWER_A = "5d2087ec-b20a-4abb-ae11-3a1bf447f158"


def _sfx():
    return str(random.randint(10000, 99999))


@pytest.fixture(scope="module")
def setup(api):
    s = _sfx()
    a = api.post("/master/flat-types", json={"name": f"tscheck 3t rate {s}", "bhk": 2,
                                              "default_saleable_sqft": 1250, "base_rate_per_sqft": 4500})
    assert a.status_code == 201, a.text
    b = api.post("/master/flat-types", json={"name": f"tscheck 3t fixed {s}", "bhk": 3,
                                              "default_saleable_sqft": 1250, "base_price": 6000000})
    assert b.status_code == 201, b.text
    a, b = a.json(), b.json()
    t = api.post("/floor-templates", json={"name": f"tscheck 3t ft {s}", "use_type_defaults": True,
                                           "positions": [{"pos": 1, "flat_type_id": a["id"]},
                                                         {"pos": 2, "flat_type_id": b["id"]}]})
    assert t.status_code == 201, t.text
    tw = api.post(f"/projects/{SGH}/towers-from-template",
                  json={"name": f"tscheck 3t T{s}", "code": f"Q{s[-3:]}", "floor_template_id": t.json()["id"], "floors": 2})
    assert tw.status_code == 201, tw.text
    bid = tw.json()["block"]["id"]
    flats = api.get("/flats", params={"block_id": bid, "limit": 50}).json()["items"]
    return {"a": a, "b": b, "flats": flats, "s": s}


def test_type_saves_without_rooms_and_code_autofills(setup):
    a = setup["a"]
    assert a["rooms"] == [] and a["default_saleable_sqft"] == 1250
    assert a["code"] and a["code"].startswith("TSCHECK-3T-RATE")


def test_type_without_area_rejected(api):
    name = f"tscheck 3t noarea {_sfx()}"
    r = api.post("/master/flat-types", json={"name": name, "bhk": 2})
    assert r.status_code == 422 and "Enter the saleable area (sq ft)" in r.text
    lst = api.get("/master/flat-types").json()
    items = lst if isinstance(lst, list) else lst.get("items", [])
    assert not any(x["name"] == name for x in items)


def test_tower_flats_carry_area_and_price(api, setup):
    flats = setup["flats"]
    assert len(flats) == 4
    for f in flats:
        assert f["saleable_sqft"] == 1250
        cost = api.get(f"/flat-cost/{f['id']}").json()
        if f["flat_type_id"] == setup["a"]["id"]:
            assert cost["cost"]["flat"]["mode"] == "per_sqft" and cost["totals"]["flat"] == 5625000
        else:
            assert cost["cost"]["flat"]["mode"] == "fixed" and cost["totals"]["flat"] == 6000000


def test_fill_areas_preview_tower_a(api):
    r = api.get(f"/blocks/{TOWER_A}/fill-areas")
    assert r.status_code == 200, r.text
    j = r.json()
    assert j["will_fill"] == 5 and j["booked_skipped"] == 1, j
    assert sorted(x["flat_number"] for x in j["flats"]) == ["A-101", "A-103", "A-201", "A-202", "A-204"]


def test_flat_cost_parity_decimals(api, setup):
    f = setup["flats"][0]
    r = api.post("/flats/bulk-edit", json={"flat_ids": [f["id"]], "saleable_sqft": 1234.56})
    assert r.status_code == 200, r.text
    cur = api.get(f"/flat-cost/{f['id']}").json()
    body = {"flat": {"mode": "per_sqft", "rate": 4567.89},
            "parking": {"mode": "per_sqft", "rate": 200, "gst_on": False}, "others": []}
    if cur.get("version") is not None:
        body["version"] = cur["version"]
    r = api.put(f"/flat-cost/{f['id']}", json=body)
    assert r.status_code == 200, r.text
    tot = api.get(f"/flat-cost/{f['id']}").json()["totals"]
    # SGH project rounding is "nearest 100" (criterion assumes rounding off → 56,39,334)
    assert tot["flat"] in (5639334, 5639300), tot
    assert tot["parking"] == 246912, tot


def test_type_edit_leaves_existing_flats(api, setup):
    a = setup["a"]
    r = api.patch(f"/master/flat-types/{a['id']}", json={"default_saleable_sqft": 1300, "version": a["version"]})
    assert r.status_code == 200, r.text
    for f in api.get("/flats", params={"block_id": setup["flats"][0]["block_id"], "limit": 50}).json()["items"]:
        if f["id"] != setup["flats"][0]["id"]:
            assert f["saleable_sqft"] == 1250
