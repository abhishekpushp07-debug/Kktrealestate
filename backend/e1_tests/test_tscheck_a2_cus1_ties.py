from _a2 import login, cus, fin
def test_cus1_ties_fin1_and_c360_statement_and_family():
    c = login("admin@kkt.in")
    for f in ({}, {"customer_type": ["Regular"]}):
        d, f1 = cus(c, "CUS-1", **f), fin(c, "FIN-1", **f)
        t = d["totals"]
        assert (t["due"], t["advance"], t["net"]) == (f1["totals"]["due"], f1["totals"]["advance"], f1["totals"]["net"]), (t, f1["totals"])
    d = cus(c, "CUS-1")
    assert d["totals"]["customers"] >= 79 and d["totals"]["bookings"] >= 85, d["totals"]  # moved by tscheck-rc bookings
    types = [x["customer_type"] for x in d["customers"]]
    assert types == sorted(types, key=lambda t: t != "Regular"), "Regular must come before Family"
    fam = [x for x in d["customers"] if x["customer_type"] == "Family"]
    assert [x["customer"] for x in fam] == ["Ajay Malhotra"]
    fb = [b for b in d["blocks"] if b["type"] == "Family"][0]
    assert fb["customers"] == 1 and fb["due"] == fam[0]["due"]
    # 3 sampled customers vs Customer 360 + classic statement
    sample = [d["customers"][0], d["customers"][len(d["customers"]) // 2], fam[0]]
    for x in sample:
        mine = {b["id"]: b for b in c.get(f"/customers/{x['customer_id']}").json()["bookings"]}
        ss = [mine[b["booking_id"]]["summary"] for b in x["bookings"]]
        assert x["billed"] == sum(s["total_udhar_paise"] for s in ss), x["customer"]
        assert x["received"] + x["waived"] == sum(s["total_jama_paise"] for s in ss), x["customer"]
        assert x["due"] == sum(max(s[k], 0) for s in ss for k in ("cash_due_paise", "account_due_paise", "other_charges_due_paise")), x["customer"]
        st = c.get("/reports/v3/customer-statement", params={"customer": x["customer_id"]}).json()["totals"]
        assert (x["billed"], x["received"], x["waived"], x["net"]) == (st["bill"], st["received"], st["waived"], st["balance"]), (x["customer"], st)
def test_cus1_same_customer_set_admin_and_account_only():
    a = cus(login("admin@kkt.in"), "CUS-1"); o = cus(login("accounts.ao@kkt.in"), "CUS-1")
    assert {x["code"] for x in a["customers"]} == {x["code"] for x in o["customers"]}
    assert (o["totals"]["customers"], o["totals"]["bookings"]) == (a["totals"]["customers"], a["totals"]["bookings"])
