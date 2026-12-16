"""JRN-323..329: one stage plan per tower; one payment plan per tower; guards."""
import datetime
from _h3p import client, setup_world, ok


def rows(sids, pcts):
    return [{"stage_id": s, "percent": p} for s, p in zip(sids, pcts)]


def test_tower_stage_and_payment_plans():
    c = client()
    w = setup_world(c, towers=("Olive", "Rose"))
    bare = setup_world(c, towers=("Bare",), stage_plan=False)
    pid, s, u = w["pid"], w["sids"], w["u"]
    ol, ro = w["towers"]["Olive"], w["towers"]["Rose"]
    assert [x["stage_id"] for x in ok(c.get(f"/blocks/{ol['id']}/construction"))["stages"]] == s
    again = c.post("/stage-plans", json={"name": "xx again", "project_id": pid, "block_id": ol["id"], "stage_ids": s})
    assert again.status_code == 409 and "already has a stage plan — editing it" in again.text
    bad = c.post("/tower-payment-plans", json={"project_id": pid, "plans": [
        {"block_id": ol["id"], "name": f"tscheck-3p-Olive A {u}", "rows": rows(s, [10, 10, 20, 20, 20, 20])},
        {"block_id": ro["id"], "name": f"tscheck-3p-Rose A {u}", "rows": rows(s, [10, 10, 20, 20, 20, 10])}]})
    assert bad.status_code == 422 and "90 % — add 10 %" in bad.text, bad.text
    good = ok(c.post("/tower-payment-plans", json={"project_id": pid, "plans": [
        {"block_id": ol["id"], "name": f"tscheck-3p-Olive A {u}", "rows": rows(s, [10, 10, 20, 20, 20, 20])},
        {"block_id": ro["id"], "name": f"tscheck-3p-Rose A {u}", "rows": rows(s, [10, 10, 20, 20, 20, 20])}]}))
    assert good["created"] == 2
    op, rp = good["items"]
    assert op["block_id"] == ol["id"] and rp["block_id"] == ro["id"]
    share = c.post("/payment-plan-assignments", json={"payment_plan_id": op["id"], "project_id": pid, "block_id": ro["id"]})
    assert share.status_code == 409 and "A payment plan belongs to one tower — copy it instead" in share.text
    nb = c.post("/tower-payment-plans", json={"project_id": bare["pid"], "plans": [
        {"block_id": bare["towers"]["Bare"]["id"], "name": "tscheck-3p-bare", "rows": rows(bare["sids"][:1], [100])}]})
    assert nb.status_code == 422 and "has no stage plan yet" in nb.text
    rm = c.patch(f"/stage-plans/{ol['sp']}", json={"name": "Olive stage plan", "project_id": pid, "block_id": ol["id"], "stage_ids": s[:-1]})
    assert rm.status_code == 409 and f"Used by payment plan tscheck-3p-Olive A {u} — change the plan first" in rm.text, rm.text
    ok(c.post(f"/blocks/{ol['id']}/construction/stage", json={"stage_id": s[1], "completed_on": datetime.date.today().isoformat()}))
    mv = c.patch(f"/stage-plans/{ol['sp']}", json={"name": "Olive stage plan", "project_id": pid, "block_id": ol["id"],
                                                   "stage_ids": [s[0], s[2], s[1]] + s[3:]})
    assert mv.status_code == 409 and "Completed stages can't be removed or moved" in mv.text
