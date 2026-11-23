"""3P-B/C: one stage plan per tower (protected stages) and one payment plan per tower, built on that tower's own stages."""

import uuid

import requests

from tests.test_phase_m_masters import BASE, _get, admin  # noqa: F401


def _tower(h, proj, name):
    ft = _get(h, "/master/flat-types", page_size=50)["items"][0]
    code = f"Q{uuid.uuid4().hex[:3].upper()}"
    r = requests.post(
        f"{BASE}/blocks",
        headers=h,
        json={
            "project_id": proj["id"],
            "block_type_id": _get(h, "/master/block-types", page_size=50)["items"][0]["id"],
            "name": f"tscheck-3p-{name}-{code}",
            "code": code,
            "floors": 1,
            "flats_per_floor": 1,
            "floor_start": 1,
            "numbering_pattern": "{block}-{floor}{pos2}",
            "position_flat_types": [{"position": 1, "flat_type_id": ft["id"]}],
            "rate_per_sqft": 4000,
        },
        timeout=60,
    )
    assert r.status_code == 201, r.text
    return r.json()


def _req(method, h, p, body):
    return requests.request(method, f"{BASE}{p}", headers=h, json=body, timeout=60)


def test_tower_stage_plan_and_tower_payment_plans(admin):  # noqa: F811
    h = admin
    proj = _get(h, "/projects", page_size=50)["items"][0]
    olive, rose, bare = _tower(h, proj, "Olive"), _tower(h, proj, "Rose"), _tower(h, proj, "Bare")
    st = [s for s in _get(h, "/master/construction-stages", page_size=200)["items"] if s["is_active"]]
    booking = next(s for s in st if s.get("code") == "BOOKING")
    others = [s for s in st if s["id"] != booking["id"]][:5]
    o_ids = [booking["id"]] + [s["id"] for s in others]  # 6 stages
    r_ids = [booking["id"]] + [s["id"] for s in others[:3]]  # 4 stages
    sp = _req("POST", h, "/stage-plans", {"name": "Olive stage plan", "display_name": "Olive stage plan",
              "project_id": proj["id"], "block_id": olive["id"], "stage_ids": o_ids})  # fmt: skip
    assert sp.status_code == 201, sp.text
    assert [s["stage_id"] for s in _get(h, f"/blocks/{olive['id']}/construction")["stages"]] == o_ids  # same list
    again = _req(
        "POST", h, "/stage-plans", {"name": "x2", "project_id": proj["id"], "block_id": olive["id"], "stage_ids": o_ids}
    )
    assert again.status_code == 409 and "already has a stage plan — editing it" in again.json()["detail"]
    assert (
        _req(
            "POST",
            h,
            "/stage-plans",
            {"name": "Rose sp", "project_id": proj["id"], "block_id": rose["id"], "stage_ids": r_ids},
        ).status_code
        == 201
    )

    # payment plans: Rose at 90 % is refused, nothing is saved
    def plan(block, ids, pcts, name):
        return {
            "block_id": block["id"],
            "name": name,
            "rows": [{"stage_id": s, "percent": p} for s, p in zip(ids, pcts)],
        }

    tag = uuid.uuid4().hex[:4]
    bad = _req("POST", h, "/tower-payment-plans", {"project_id": proj["id"], "plans": [
        plan(olive, o_ids, [10, 10, 20, 20, 20, 20], f"Olive – CLP {tag}"), plan(rose, r_ids, [10, 30, 30, 20], f"Rose – CLP {tag}")]})  # fmt: skip
    assert bad.status_code == 422 and "90 % — add 10 %" in bad.json()["detail"], bad.text
    assert not _get(h, "/payment-plans/structured", block_id=olive["id"])["items"]
    ok = _req("POST", h, "/tower-payment-plans", {"project_id": proj["id"], "plans": [
        plan(olive, o_ids, [10, 10, 20, 20, 20, 20], f"Olive – CLP {tag}"), plan(rose, r_ids, [10, 30, 30, 30], f"Rose – CLP {tag}")]})  # fmt: skip
    assert ok.status_code == 201 and ok.json()["created"] == 2, ok.text
    op, rp = ok.json()["items"]
    assert op["one_tower"] and op["block_id"] == olive["id"] and rp["block_id"] == rose["id"]
    assert op["installments"][0]["trigger_type"] == "ON_BOOKING"
    assert all(i["trigger_type"] == "ON_STAGE" for i in op["installments"][1:])
    olive_plans = _get(h, f"/projects/{proj['id']}/blocks/{olive['id']}/payment-plans")["items"]
    assert olive_plans[0]["id"] == op["id"] and olive_plans[0]["is_default"]  # the tower's own default comes first
    assert [p["id"] for p in olive_plans if p["is_default"] and p["assignment_scope"] == "block"] == [op["id"]]
    assert rp["id"] not in [p["id"] for p in olive_plans]
    # one plan, one tower
    share = _req(
        "POST",
        h,
        "/payment-plan-assignments",
        {"payment_plan_id": op["id"], "project_id": proj["id"], "block_id": rose["id"]},
    )
    assert (
        share.status_code == 409 and share.json()["detail"] == "A payment plan belongs to one tower — copy it instead"
    )
    whole = _req("POST", h, "/payment-plan-assignments", {"payment_plan_id": op["id"], "project_id": proj["id"]})
    assert whole.status_code == 409
    # a stage not in the tower's plan is refused
    stray = next(s for s in st if s["id"] not in r_ids)
    nope = _req(
        "POST",
        h,
        "/tower-payment-plans",
        {"project_id": proj["id"], "plans": [plan(rose, [stray["id"]], [100], f"Rose x {tag}")]},
    )
    assert (
        nope.status_code == 422
        and nope.json()["detail"] == f"Stage {stray['name']} is not in {rose['name']}'s stage plan"
    )
    # a tower with no stage plan
    none = _req(
        "POST",
        h,
        "/tower-payment-plans",
        {"project_id": proj["id"], "plans": [plan(bare, [booking["id"]], [100], "Bare plan")]},
    )
    assert none.status_code == 422 and "has no stage plan yet" in none.json()["detail"]
    # protected stages: used by Olive – CLP, can't be removed
    spid = sp.json()["id"]
    rm = _req(
        "PATCH",
        h,
        f"/stage-plans/{spid}",
        {"name": "Olive stage plan", "project_id": proj["id"], "block_id": olive["id"], "stage_ids": o_ids[:-1]},
    )
    assert (
        rm.status_code == 409
        and rm.json()["detail"] == f"Used by payment plan Olive – CLP {tag} — change the plan first"
    )
    # complete stage 2, then removing/moving it is refused
    done = _req(
        "POST", h, f"/blocks/{olive['id']}/construction/stage", {"stage_id": o_ids[1], "completed_on": "2026-11-20"}
    )
    assert done.status_code == 200, done.text
    mv = _req("PATCH", h, f"/stage-plans/{spid}", {"name": "Olive stage plan", "project_id": proj["id"], "block_id": olive["id"],
              "stage_ids": [o_ids[0], o_ids[2], o_ids[1]] + o_ids[3:]})  # fmt: skip
    assert mv.status_code == 409 and mv.json()["detail"] == "Completed stages can't be removed or moved"
    # version: a stale edit is refused in plain words; the current version saves (rename + add a stage)
    ver = _get(h, f"/projects/{proj['id']}/plans")["towers"]
    v = next(r for r in ver if r["block_id"] == olive["id"])["stage_plan"]["version"]
    extra = next(s["id"] for s in st if s["id"] not in o_ids)
    body = {
        "name": "Olive stage plan",
        "display_name": "Olive plan 2",
        "project_id": proj["id"],
        "block_id": olive["id"],
    }
    stale = _req("PATCH", h, f"/stage-plans/{spid}", {**body, "stage_ids": o_ids + [extra], "version": v - 1})
    assert stale.status_code == 409 and stale.json()["detail"] == "Changed by someone else — reload"
    okp = _req("PATCH", h, f"/stage-plans/{spid}", {**body, "stage_ids": o_ids + [extra], "version": v})
    assert okp.status_code == 200, okp.text
    body["display_name"] = ""  # '' clears the plan's own name → shown as "<Tower> stage plan" again
    assert _req("PATCH", h, f"/stage-plans/{spid}", {**body, "stage_ids": o_ids, "version": v + 1}).status_code == 200
    cleared = next(r for r in _get(h, f"/projects/{proj['id']}/plans")["towers"] if r["block_id"] == olive["id"])
    assert cleared["stage_plan"]["display_name"] is None and cleared["stage_plan"]["name"] == "Olive stage plan"
    body["display_name"] = "Olive stage plan"
    assert _req("PATCH", h, f"/stage-plans/{spid}", {**body, "stage_ids": o_ids, "version": v + 2}).status_code == 200
    rows = {r["block_id"]: r for r in _get(h, f"/projects/{proj['id']}/plans")["towers"]}
    assert rows[olive["id"]]["stage_plan"]["display_name"] == "Olive stage plan"
    assert not next(p for p in rows[olive["id"]]["payment_plans"] if p["id"] == op["id"])["shared"]
