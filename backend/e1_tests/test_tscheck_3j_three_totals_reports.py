from _h3j import admin, customer, find_booking  # noqa: F401

AMIT = (535011500, 215283500, 319728000)  # deal, agreement, p5 (paise)


def _row(c, key, name, flat, bid=None):
    d = c.get(f"/reports/v3/{key}", params={"page_size": 500}); assert d.status_code == 200, d.text[:300]
    for x in d.json()["rows"]:
        s = json.dumps(x)
        if name in s and (flat in s or (bid and x.get("booking_id") == bid)): return d.json(), x
    raise AssertionError(f"{name} {flat} not in {key}")


import json


def test_amit_three_totals_on_booking_and_reports():
    c = admin(); b = find_booking(c, "Amit Kumar Sinha", "A-604")
    t = c.get(f"/bookings/{b['id']}").json()["three_totals"]
    assert (t["total_deal_value_paise"], t["total_agreement_value_paise"], t["total_p5_paise"]) == AMIT, t
    for key in ("booking-register", "customer-status", "outstanding", "cash-vs-account", "discount-register"):
        try:
            _, x = _row(c, key, "Amit Kumar Sinha", "A-604", b["id"])
        except AssertionError:
            if key == "discount-register": continue   # Amit has no discount
            raise
        assert (x["total_deal_value"], x["total_agreement_value"], x["total_p5"]) == AMIT, (key, x)


def test_spot_checks_vikash_neha_anjali_santosh_sunita():
    c = admin()
    want = {("Vikash Jha", "V12"): (7318350, 11896350), ("Neha Thakur", "A-104"): (1985730, 4892730),
            ("Anjali Malhotra", "V3"): (4545000, 9660000), ("Santosh Jha", "V1"): (4000000, 10000000),
            ("Sunita Sinha", "V11"): (11513250, 11513250)}
    for (n, f), (agr, deal) in want.items():
        p = c.get(f"/bookings/{find_booking(c, n, f)['id']}").json()["pricing"]["price"]
        assert (p["total_agreement_value"], p["total_deal_value"]) == (agr, deal), (n, p["total_agreement_value"], p["total_deal_value"])
    p = c.get(f"/bookings/{find_booking(c, 'Anjali Malhotra', 'V3')['id']}").json()["pricing"]["price"]
    assert p["gst_account"]["percent"] == 1.0 and p["gst_account"]["amount"] == 45000


def test_no_pre_gst_agreement_value_column():
    """Nowhere may a column labelled 'Agreement value' carry the pre-GST total (₹53,28,800 for Amit)."""
    c = admin(); bad = []
    for key in ("booking-register", "customer-status"):
        d, x = _row(c, key, "Amit Kumar Sinha", "A-604")
        for col in d["cols"]:
            if col["label"].lower() == "agreement value" and x.get(col["key"]) == 532880000: bad.append(key)
    assert not bad, f"'Agreement value' column shows pre-GST ₹53,28,800 in: {bad}"


def test_price_list_speaks_v2():
    c = admin(); d = c.get("/reports/v3/price-list").json()
    labels = [x["label"] for x in d["meta"]["columns"]]
    for want in ("Flat value", "Parking", "Maintenance", "Other costs", "Total (before GST)", "Cost"):
        assert want in labels, f"price list columns {labels} miss {want}"


def test_cancelled_excluded_and_every_report_opens():
    c = admin(); keys = []
    def walk(o):
        if isinstance(o, dict):
            if "key" in o and "title" in o: keys.append(o["key"] if o.get("live", True) else "legacy:" + o.get("legacy", o["key"]))
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(c.get("/reports/v3").json()); keys = sorted(set(keys)); assert len(keys) >= 50
    errs = [(k, r.status_code) for k in keys if (r := c.get(f"/reports/{k[7:]}" if k.startswith("legacy:") else f"/reports/v3/{k}")).status_code != 200]
    assert not errs, errs
    d = c.get("/reports/v3/outstanding", params={"page_size": 500}).json()
    assert not any("Ashok Jha" in json.dumps(x) and "A-602" in json.dumps(x) for x in d["rows"])
