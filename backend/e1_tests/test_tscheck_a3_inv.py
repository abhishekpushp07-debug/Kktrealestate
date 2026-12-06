"""A3 JRN-457..462: INV-1..5 equal classic reports; INV-3 hidden for accounts.ao; leak scan; exports; headlines."""
import json, re
from conftest import login

P = "8e4ef80c-0ce8-4fe6-8c46-7b552afe0d8a"; TB = "cabe48b7-d5fe-40ed-ae75-0ab01d693877"


def inv(c, n, **f):
    r = c.post(f"/powerful/inv/INV-{n}", json={"filters": f}); return r


def v3(c, k, **q):
    r = c.get(f"/reports/v3/{k}", params=q); assert r.status_code == 200, r.text; return r.json()["totals"]


def test_inv1_counts_equal_classic():
    c = login("admin@kkt.in"); t = inv(c, 1).json()["totals"]; k = v3(c, "inventory-status")["by_status"]
    assert t["total"] == sum(k.values())
    for a, b in [("available", "Available"), ("hold", "Hold"), ("booked", "Booked"), ("sold", "Sold"),
                 ("blocked", "Blocked"), ("not_for_sale", "Not for sale")]:
        assert t[a] == k.get(b, 0), (a, t, k)
    assert t["landowner"] >= 1


def test_inv2_tower_filter_equals_price_list():
    c = login("admin@kkt.in"); t = inv(c, 2, projects=[P], towers=[TB]).json()["totals"]
    k = v3(c, "price-list", project=P, tower=TB)
    assert t["units"] == k["flats"] and t["value"] == k["price"] and t["area"] == k["area"], (t, k)


def test_inv3_admin_equals_realised_and_ao_hidden():
    c = login("admin@kkt.in"); t = inv(c, 3).json()["totals"]; k = v3(c, "realised-rate")
    assert t["area_sold"] == k["area"], (t, k)
    ao = login("accounts.ao@kkt.in"); r = inv(ao, 3)
    if r.status_code == 200:
        j = r.json(); s = json.dumps(j)
        for key in ("agreement_value", "realised_rate", "list_value", "discount"):
            assert f'"{key}"' not in s, key
    else:
        assert r.status_code in (403, 404)


def test_inv4_holds_and_landowner():
    c = login("admin@kkt.in"); j = inv(c, 4).json(); k = v3(c, "hold-register")
    assert j["totals"]["on_hold"] == k["holds"]
    s = json.dumps(j["holds"]) + json.dumps(j["landowner"])
    assert "B-202" in s and "B-203" in json.dumps(j["landowner"])
    assert j["totals"]["expiring_7d"] >= 1


def test_inv5_parking_equals_classic():
    c = login("admin@kkt.in"); t = inv(c, 5, projects=[P]).json()["totals"]; k = v3(c, "parking", project=P)["by_status"]
    assert t["free"] == k["Available"] == 84 and t["allotted"] == k["Allotted"] + k["Attached"] == 36, (t, k)


def test_ao_leak_scan_and_drills():
    ao = login("accounts.ao@kkt.in")
    for n in (2, 3, 4, 5):
        r = inv(ao, n); assert r.status_code == 200, (n, r.text[:200])
        s = r.text
        s2 = re.sub(r'"(flat|flat_code|flat_number)": ?"[^"]*"', '', s)
        s2 = s2.replace("· P5", "")  # villa flat number P5 is data
        for w in ("P5", "Cash", "Counter"):
            assert not re.search(rf"\b{w}\b", s2), (n, w, s2[max(0, s2.find(w) - 80):s2.find(w) + 40])
        d = ao.post(f"/powerful/inv/INV-{n}/drill", json={"filters": {}, "by": "tower"})
        assert d.status_code == 200, (n, d.text[:200])


def test_exports_pdf_excel():
    c = login("admin@kkt.in")
    for n in range(1, 6):
        for fmt in ("pdf", "xlsx"):
            r = c.post(f"/powerful/inv/INV-{n}/export/{fmt}", json={"filters": {"projects": [P]}})
            assert r.status_code in (200, 202), (n, fmt, r.text[:200])


def test_headlines_equal_reports():
    c = login("admin@kkt.in"); h = c.get("/powerful/headlines").text
    a = inv(c, 1).json()["totals"]["available"]; u = inv(c, 2).json()["totals"]["value"]
    assert "INV-1" in h and "INV-2" in h, h[:300]
    assert str(a) in h and str(u) in h, h[:800]
