"""JRN-331/332/333: ₹1 Cr flat, Account ₹40 L / P5 ₹60 L, P5-first: stage complete raises the right single bill."""
import datetime
from _h3p import client, setup_world, tower_plan, book_1cr, ok

L = 100_000_00  # ₹1 L in paise


def demands(c, bk):
    return [(i["seq"], i["cash_expected_paise"], i["account_expected_paise"])
            for i in ok(c.get(f"/bookings/{bk}/schedule"))["items"] if i.get("demand_id")]


def test_stage_complete_dues():
    c = client()
    w = setup_world(c)
    p = tower_plan(c, w, "Olive", [10, 10, 20, 20, 40, 0])  # Slab4 = 0 %
    b = book_1cr(c, w, "Olive", p["id"])
    assert b["billing_rule"] == "p5_first"
    assert demands(c, b["id"]) == [(1, 6 * L, 4 * L)]
    led = ok(c.get(f"/bookings/{b['id']}/ledger"))["rows"]
    assert led[0]["other_charges_due_paise"] == 4_000_00  # GST ₹4,000
    blk, s = w["towers"]["Olive"]["id"], w["sids"]
    today = datetime.date.today().isoformat()
    ok(c.post(f"/blocks/{blk}/construction/stage", json={"stage_id": s[1], "completed_on": today}))
    assert demands(c, b["id"]) == [(1, 6 * L, 4 * L), (2, 10 * L, 0)]
    c.post(f"/blocks/{blk}/construction/stage", json={"stage_id": s[1], "completed_on": today})  # re-save
    assert demands(c, b["id"]) == [(1, 6 * L, 4 * L), (2, 10 * L, 0)]
    ok(c.post(f"/blocks/{blk}/construction/stage", json={"stage_id": s[2], "completed_on": today}))
    d = demands(c, b["id"])
    assert d == [(1, 6 * L, 4 * L), (2, 10 * L, 0), (3, 20 * L, 0)] and sum(x[1] for x in d) == 36 * L
    for st in s[3:]:  # Slab2, Slab3, then the 0 % Slab4
        ok(c.post(f"/blocks/{blk}/construction/stage", json={"stage_id": st, "completed_on": today}))
    d = demands(c, b["id"])
    assert len(d) == 5 and all(x[1] + x[2] > 0 for x in d), d  # no ₹0 bill for the 0 % stage
