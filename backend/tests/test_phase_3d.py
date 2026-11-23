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
    """3D1: exact What's-left labels, tower stage-plan link, held-until-agreement, type names (display only)."""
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
    assert "held_until_agreement_paise" in sch and sch["held_until_agreement_paise"] >= 0


def test_held_total_rule():
    from services import billing_rule as BR

    b = {"billing_rule": "p5_first", "account_agreed_paise": 40_00_000_00}
    assert BR.held_total(b) == 36_00_000_00
    assert BR.held_total({**b, "agreement": {"status": "Signed"}}) == 0
    assert BR.held_total({**b, "billing_rule": "proportional"}) == 0
