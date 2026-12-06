"""3D Day-1 from zero: a new tower from a floor template has flats WITH area and NO stages; a "…booking" stage bills on
booking by default; the What's-left steps count honestly; official document numbers lead. Records are tscheck-3d-*."""

import uuid

import requests

from tests.conftest import BASE


def _r(h, m, p, body=None, **params):
    r = requests.request(m, f"{BASE}/api{p}", headers=h, json=body, params=params, timeout=120)
    return r


def _ok(r, code=200):
    assert r.status_code == code, f"{r.request.method} {r.url}: {r.status_code} {r.text[:300]}"
    return r.json()


def test_day1_tower_stages_and_due_when(admin_headers):
    h = admin_headers
    tag = uuid.uuid4().hex[:4].upper()
    proj = _ok(_r(h, "GET", "/projects", page_size=50))["items"][0]
    ft = _ok(_r(h, "GET", "/master/flat-types", page_size=100))["items"][0]
    flt = _ok(
        _r(
            h,
            "POST",
            "/floor-templates",
            {
                "name": f"tscheck-3d-FT {tag}",
                "positions": [{"pos": 1, "flat_type_id": ft["id"]}, {"pos": 2, "flat_type_id": ft["id"]}],
            },
        ),  # fmt: skip
        201,
    )
    assert flt["use_type_defaults"] is True  # REQ-608
    out = _ok(
        _r(
            h,
            "POST",
            f"/projects/{proj['id']}/towers-from-template",
            {"name": f"tscheck-3d-Olive {tag}", "code": f"O{tag[:3]}", "floors": 3, "floor_template_id": flt["id"]},
        ),  # fmt: skip
        201,
    )
    blk = out["block"]
    assert out["floors_applied"] == 3 and out["flats_created"] == 6  # REQ-618: one save
    flats = _ok(_r(h, "GET", "/flats", block_id=blk["id"], page_size=50))["items"]
    assert len(flats) == 6 and all(f["saleable_sqft"] for f in flats), flats  # REQ-609
    con = _ok(_r(h, "GET", f"/blocks/{blk['id']}/construction"))
    assert con["stages"] == []  # REQ-614: no stages until the stage plan is saved
    steps = {s["key"]: s for s in _ok(_r(h, "GET", f"/projects/{proj['id']}/setup"))["steps"]}
    assert list(steps) == ["towers", "flats", "priced", "stage_plans", "payment_plans"] and all(
        s["to"] for s in steps.values()
    )

    # a user-made "…booking" stage: Due when defaults to On booking date (REQ-604/605)
    st = _ok(
        _r(
            h,
            "POST",
            "/master/construction-stages",
            {"name": f"tscheck-3d-Olive booking {tag}", "code": f"T3DB{tag}", "seq_hint": 1},
        ),  # fmt: skip
        201,
    )
    slab = _ok(
        _r(
            h,
            "POST",
            "/master/construction-stages",
            {"name": f"tscheck-3d-Slab {tag}", "code": f"T3DS{tag}", "seq_hint": 2},
        ),  # fmt: skip
        201,
    )
    roof = _ok(
        _r(
            h,
            "POST",
            "/master/construction-stages",
            {"name": f"tscheck-3d-Roof {tag}", "code": f"T3DR{tag}", "seq_hint": 3},
        ),  # fmt: skip
        201,
    )
    ids = [st["id"], slab["id"], roof["id"]]
    _ok(_r(h, "POST", "/stage-plans", {"name": f"tscheck-3d-sp {tag}", "project_id": proj["id"], "block_id": blk["id"], "stage_ids": ids}), 201)  # fmt: skip
    assert [s["stage_id"] for s in _ok(_r(h, "GET", f"/blocks/{blk['id']}/construction"))["stages"]] == ids
    rows = [{"stage_id": ids[0], "percent": 10}, {"stage_id": ids[1], "percent": 40, "due_when": "booking"},
            {"stage_id": ids[2], "percent": 50}]  # fmt: skip
    plan = _ok(
        _r(
            h,
            "POST",
            "/tower-payment-plans",
            {
                "project_id": proj["id"],
                "plans": [{"block_id": blk["id"], "name": f"tscheck-3d-CLP {tag}", "rows": rows}],
            },
        ),  # fmt: skip
        201,
    )["items"][0]
    trig = [(i["name"], i["trigger_type"]) for i in plan["installments"]]
    assert trig == [(st["name"], "ON_BOOKING"), (slab["name"], "ON_BOOKING"), (roof["name"], "ON_STAGE")], trig
    rows[0]["due_when"] = "stage"
    plan2 = _ok(
        _r(
            h,
            "POST",
            "/tower-payment-plans",
            {
                "project_id": proj["id"],
                "plans": [{"block_id": blk["id"], "name": f"tscheck-3d-CLP2 {tag}", "rows": rows}],
            },
        ),  # fmt: skip
        201,
    )["items"][0]
    assert plan2["installments"][0]["trigger_type"] == "ON_STAGE"  # explicit choice wins


def test_flat_cost_offers_type_area_and_doc_numbers(admin_headers):
    h = admin_headers
    f = _ok(_r(h, "GET", "/flats", page_size=1))["items"][0]
    fc = _ok(_r(h, "GET", f"/flat-cost/{f['id']}"))
    assert "type_saleable_sqft" in fc and "flat_type_name" in fc  # REQ-610
    pays = _ok(_r(h, "GET", "/payments", page_size=20))["items"]
    assert pays and all("document_number" in p for p in pays)  # REQ-627
    assert any(p["document_number"] for p in pays)
    dl = _ok(_r(h, "POST", "/universal/reports/dues-list", {"filters": {}}))
    assert dl["ties"] and all(t["ok"] for t in dl["ties"])  # REQ-633


def test_3d1_guidance_fields(admin_headers):
    """3D1: exact What's-left labels, tower stage-plan link, the before-agreement line (3O), type names."""
    h = admin_headers
    proj = _ok(_r(h, "GET", "/projects", page_size=50))["items"][0]
    st = _ok(_r(h, "GET", f"/projects/{proj['id']}/structure"))
    for t in st["towers"]:
        for c in t["checks"]:
            assert "saleable area / price" not in c["label"]
            if c["code"] == "no_stage_plan":
                assert c["fix"]["to"] == f"/masters/stage-plans?project={proj['id']}&block={t['id']}"
    bk = _ok(_r(h, "GET", "/bookings", page_size=1))["items"][0]
    full = _ok(_r(h, "GET", f"/bookings/{bk['id']}"))
    assert "flat_type_name" in full
    sch = _ok(_r(h, "GET", f"/bookings/{bk['id']}/schedule"))
    assert "held_until_agreement_paise" not in sch and "before_agreement_line" in sch


def test_before_agreement_line_rule():
    """3O REQ-654 (replaces the 3D1 held_total rule)."""
    from services import billing_rule as BR

    b = {"billing_rule": "p5_first", "account_agreed_paise": 40_00_000_00}
    assert BR.before_agreement_line(b) == (
        "Before agreement: Account stays at ₹4,00,000 until P5 is fully billed; after that, Account bills continue "
        "marked 'Agreement pending'"
    )
    assert BR.before_agreement_line({**b, "agreement": {"status": "Signed"}}) is None
    assert BR.before_agreement_line({**b, "billing_rule": "proportional"}) is None


def _print_vs_erp(rule, plan=None):
    """One event loop: load an Active booking of this rule, return (printed rows, ERP rows) or None."""
    import asyncio
    import os

    from motor.motor_asyncio import AsyncIOMotorClient

    from services import pdf_builders
    from services.dues_engine import schedule

    async def go():
        db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
        pdf_builders.db = db
        b = await db.bookings.find_one({"billing_rule": rule, "status": "Active"}, {"_id": 0})
        if not b:
            return None
        if plan:
            b = {**b, "payment_plan_snapshot": plan, "stage_markers": []}
        blk = await db.blocks.find_one({"id": b["block_id"]}, {"_id": 0, "construction_stages": 1}) or {}
        dem = [] if plan else await db.demands.find({"booking_id": b["id"], "voided": False}, {"_id": 0}).to_list(None)
        return b, await pdf_builders.print_schedule(b, dem), schedule(b, blk, dem)

    return asyncio.run(go())


def test_3d2_printed_schedule_is_the_erp_schedule():
    """3D2: allotment / cost-sheet rows == dues_engine.schedule rows, for both billing rules."""
    for rule in ("proportional", "p5_first"):
        got = _print_vs_erp(rule)
        if not got:
            continue
        _, pr, erp = got
        pr = [x for x in pr if x["incremental_percent"] is not None]  # bills outside the plan print after it
        assert [(x["seq"], x["incremental_percent"], x["cash_paise"], x["account_paise"]) for x in pr] == [
            (r["seq"], r["percent"], r["cash_expected_paise"], r["account_expected_paise"]) for r in erp
        ], rule


def test_3d2_10_30_30_30_prints_as_planned():
    from services.money import pct_of

    plan = {"name": "tscheck-3d2 10/30/30/30", "installments": [
        {"seq": i + 1, "name": f"S{i + 1}", "percent": p, "trigger_type": "ON_BOOKING" if i == 0 else "ON_STAGE"}
        for i, p in enumerate([10, 30, 30, 30])]}  # fmt: skip
    for rule in ("proportional", "p5_first"):
        got = _print_vs_erp(rule, plan)
        if not got:
            continue
        b, pr, erp = got
        assert [x["incremental_percent"] for x in pr] == [10, 30, 30, 30]
        assert [(x["cash_paise"], x["account_paise"]) for x in pr] == [
            (r["cash_expected_paise"], r["account_expected_paise"]) for r in erp
        ]
        if rule == "proportional":
            assert pr[1]["cash_paise"] == pct_of(b["cash_agreed_paise"], 30)
