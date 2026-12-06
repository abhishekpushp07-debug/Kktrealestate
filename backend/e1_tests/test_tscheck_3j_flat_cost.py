from _h3j import SGH, YE, CLUB, admin, cost_list, free_flat, find_booking, login, random  # noqa: F401


def test_per_sqft_fills_and_totals_jrn200():
    c = admin(); f = free_flat(c, YE); a = f["saleable_sqft"]
    body = {"flat": {"mode": "per_sqft", "rate": 4500}, "parking": {"mode": "fixed", "amount": 300000},
            "maintenance": {"mode": "per_sqft", "rate": 150},
            "others": [{"mode": "per_sqft", "rate": 70, "charge_type_id": CLUB}]}
    r = c.put(f"/flat-cost/{f['id']}", json=body); assert r.status_code == 200, r.text
    t = r.json()["totals"]
    assert t["flat"] == round(4500 * a) and t["maintenance"] == round(150 * a) and t["others_total"] == round(70 * a)
    assert t["total"] == round(4500 * a) + 300000 + round(150 * a) + round(70 * a), t
    if a == 1250: assert t["total"] == 6200000 and t["flat"] == 5625000


def test_fixed_mode_and_gst_preset_off_by_default():
    c = admin(); f = free_flat(c, YE)
    r = c.put(f"/flat-cost/{f['id']}", json={"flat": {"mode": "fixed", "amount": 6000000}, "parking": {"mode": "fixed", "amount": 300000},
                                              "maintenance": {"mode": "fixed", "amount": 100000}, "others": []})
    assert r.status_code == 200, r.text
    p = c.post(f"/flat-cost/{f['id']}/price", json={"p5": 1000000}).json()
    assert p["gst_parking"]["on"] is False and p["gst_maintenance"]["on"] is False and p["gst_parking"]["percent"] == 18.0


def test_parking_slot_cannot_go_to_two_flats():
    c = admin(); d = cost_list(c, SGH)
    slot = random.choice(d["free_parking"])
    fl = [x for x in d["items"] if x["status"] == "Available" and not x["locked"]][:2]
    r1 = c.post(f"/parking/{slot['id']}/attach", json={"flat_id": fl[0]["id"]}); assert r1.status_code == 200, r1.text
    try:
        r2 = c.post(f"/parking/{slot['id']}/attach", json={"flat_id": fl[1]["id"]})
        assert r2.status_code in (400, 409, 422), r2.text
    finally:
        assert c.post(f"/parking/{slot['id']}/detach", json={}).status_code == 200


def test_booked_flat_locked_and_apply_many_skips_booked():
    c = admin(); amit = find_booking(c, "Amit Kumar Sinha", "A-604")
    r = c.put(f"/flat-cost/{amit['flat_id']}", json={"flat": {"mode": "fixed", "amount": 1}, "others": []})
    assert r.status_code in (409, 423, 422, 400), r.text
    f = free_flat(c, YE)
    r = c.post("/flat-cost/apply-many", json={"flat_ids": [f["id"], amit["flat_id"]], "confirm": False,
               "cost": {"flat": {"mode": "fixed", "amount": 5000000}, "others": []}})
    assert r.status_code == 200, r.text
    j = r.json(); assert j["applied"] is False and j["skipped"] == ["A-604"] and "1 booked flat" in j["skipped_note"] and "skipped" in j["skipped_note"], j


def test_no_area_flat_blocks_per_sqft_and_sales_read_only():
    c = admin()
    s = login("sales@kkt.in"); f = free_flat(c, YE)
    r = s.put(f"/flat-cost/{f['id']}", json={"flat": {"mode": "fixed", "amount": 5000000}, "others": []})
    assert r.status_code == 403, r.text
    noarea = [x for p in (SGH, YE) for x in cost_list(c, p)["items"] if not x["saleable_sqft"] and x["status"] == "Available"]
    if noarea:
        r = c.put(f"/flat-cost/{noarea[0]['id']}", json={"flat": {"mode": "per_sqft", "rate": 4000}, "others": []})
        assert r.status_code == 422, r.text
