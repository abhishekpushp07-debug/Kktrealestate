"""JRN-389/390 (API lane): Day-1 from empty with the 3T simple flat type — no rooms, price from type defaults."""
import datetime, uuid
from _h3p import client, ok, idem


def test_day1_simple_type_to_payment_dues_tie():
    c = client()
    u = uuid.uuid4().hex[:4].upper()
    today = datetime.date.today().isoformat()
    pid = ok(c.post("/projects", json={"name": f"tscheck-3t-PRJ-{u}", "code": f"T3T{u}"}))["id"]
    # 1. simple flat type: no rooms, 1,250 sq ft at 4,500
    ft = ok(c.post("/master/flat-types", json={"name": f"tscheck-3t-FT-{u}", "bhk": 2,
                                                "default_saleable_sqft": 1250, "base_rate_per_sqft": 4500}))
    assert ft["rooms"] == []
    # 2. floor template using type defaults
    tpl = ok(c.post("/floor-templates", json={"name": f"tscheck-3t-FL-{u}", "use_type_defaults": True,
                                              "positions": [{"pos": 1, "flat_type_id": ft["id"]}]}))
    # 3. tower from template
    tw = ok(c.post(f"/projects/{pid}/towers-from-template",
                   json={"name": f"tscheck-3t-TW-{u}", "code": f"D{u}", "floor_template_id": tpl["id"], "floors": 1}))
    bid = tw["block"]["id"]
    flat = ok(c.get("/flats", params={"block_id": bid}))["items"][0]
    assert flat["saleable_sqft"] == 1250
    # 4. stage plan
    st = {s["code"]: s for s in ok(c.get("/master/construction-stages", params={"page_size": 200}))["items"]}
    sids = [st["BOOKING"]["id"], ok(c.post("/master/construction-stages",
                                           json={"name": f"tscheck-3t-Casting-{u}", "code": f"T3TCAST{u}"}))["id"]]
    ok(c.post("/stage-plans", json={"name": "3t sp", "display_name": "3t sp", "project_id": pid,
                                    "block_id": bid, "stage_ids": sids}))
    # 5. tower payment plan 20 / 80
    plan = ok(c.post("/tower-payment-plans", json={"project_id": pid, "plans": [
        {"block_id": bid, "name": f"tscheck-3t CLP {u}",
         "rows": [{"stage_id": sids[0], "percent": 20}, {"stage_id": sids[1], "percent": 80}]}]}))["items"][0]
    # 6. customer + booking priced from type defaults (no manual flat-cost)
    cost = ok(c.get(f"/flat-cost/{flat['id']}"))
    assert cost["totals"]["flat"] == 5625000, cost["totals"]
    cid = ok(c.post("/customers", json={"full_name": f"tscheck-3t cust {u}",
                                        "phone": "9" + str(uuid.uuid4().int)[:9]}))["id"]
    bk = ok(c.post("/bookings", headers=idem(), json={
        "flat_id": flat["id"], "customer_id": cid, "booking_date": today, "payment_plan_id": plan["id"],
        "price": {"p5": 3625000, "locked": {"flat_value": 5625000, "parking": 0, "maintenance": 0, "others_total": 0}}}))
    print("PLAN", plan.get("id"), [ (r.get("percent")) for r in plan.get("rows",[])], "BK plan", bk.get("payment_plan_id"), bk.get("payment_plan_name"))
    assert round(bk["agreement_value"]) == 5625000
    # 7. stage completion raises dues
    sr = ok(c.post(f"/blocks/{bid}/construction/stage", json={"stage_id": sids[1], "completed_on": today}))
    print("SCHED", [(i.get("seq"), i.get("percent"), i.get("status"), i.get("cash_expected_paise"), i.get("account_expected_paise"), bool(i.get("demand_id"))) for i in ok(c.get(f"/bookings/{bk['id']}/schedule"))["items"]], bk.get("billing_rule"), bk.get("cash_agreed"), bk.get("account_agreed"))
    dem = [d for d in ok(c.get("/payments/demands", params={"project_id": pid, "page_size": 50}))["items"]
           if d["booking_id"] == bk["id"] and not d.get("voided")]
    print("DEM", [(d["installment_name"], d["cash_demand"], d["account_demand"]) for d in dem])
    assert len(dem) == 2, dem
    billed = sum(d["cash_demand"] + d["account_demand"] for d in dem)
    assert billed > 0 and all(d["cash_demand"] + d["account_demand"] > 0 for d in dem), dem
    # 8. payment, then dues tie
    mode = {m["code"]: m["id"] for m in ok(c.get("/master/payment-modes"))["items"]}["CASH"]
    ok(c.post("/payments", headers=idem(), json={"booking_id": bk["id"], "amount": 100000, "payment_date": today,
                                                 "payment_mode_id": mode, "allocation": "auto", "remarks": "tscheck-3t"}))
    dem2 = [d for d in ok(c.get("/payments/demands", params={"project_id": pid, "page_size": 50}))["items"]
            if d["booking_id"] == bk["id"] and not d.get("voided")]
    paid = sum(d.get("paid") or 0 for d in dem2)
    bal = sum(d["total_demand"] - (d.get("paid") or 0) for d in dem2)
    assert paid == 100000, dem2[0]
    print("DEM2", [{k: d.get(k) for k in ("installment_name", "total_demand", "paid", "status")} for d in dem2])
    assert round(bal) == round(billed - 100000), (bal, billed)
