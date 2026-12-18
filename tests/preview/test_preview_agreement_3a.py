# Phase 3A Agreement gate — preview (public URL) checks on a NEW tscheck-3a- booking. Read-only on demo bookings.
import hashlib
import os
import uuid
from datetime import date, timedelta

import pytest
import requests

BASE = os.environ["REACT_APP_BACKEND_URL"].rstrip("/") + "/api"
PW = "Kkt@12345"
SGH = "8e4ef80c-0ce8-4fe6-8c46-7b552afe0d8a"
STATE = {}


def _login(email):
    r = requests.post(
        f"{BASE}/auth/login", json={"email": email, "password": PW}, timeout=30
    )
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def _post(h, path, body):
    return requests.post(
        f"{BASE}{path}",
        json=body,
        headers={**h, "Idempotency-Key": uuid.uuid4().hex},
        timeout=90,
    )


@pytest.fixture(scope="module")
def admin():
    return _login("admin@kkt.in")


@pytest.fixture(scope="module")
def sales():
    return _login("sales@kkt.in")


# Setup: customer + booking on an Available costed SGH flat
def test_01_create_customer_and_booking(admin):
    x = uuid.uuid4().hex[:6]
    phone = "90000" + str(int(x, 16) % 100000).zfill(5)
    r = _post(
        admin,
        "/customers",
        {
            "full_name": f"tscheck-3a-{x}",
            "phone": phone,
            "email": f"tscheck3a{x}@example.com",
        },
    )
    assert r.status_code in (200, 201), r.text
    STATE["customer_id"] = r.json()["id"]
    STATE["customer_name"] = f"tscheck-3a-{x}"
    c = requests.get(
        f"{BASE}/flat-cost?project_id={SGH}", headers=admin, timeout=30
    ).json()
    av = [
        f
        for f in c["items"]
        if f.get("status") == "Available" and f.get("ready") and not f.get("booking_id")
    ]
    assert av, "no available costed SGH flat"
    f = av[-1]
    t = f["totals"]
    price = {
        "discount_mode": "total",
        "discount_total": 0,
        "p5": 1500000,
        "locked": {
            "flat_value": t["flat"],
            "parking": t["parking"],
            "maintenance": t["maintenance"],
            "others_total": t["others_total"],
        },
    }
    body = {
        "flat_id": f["id"],
        "customer_id": STATE["customer_id"],
        "booking_date": date.today().isoformat(),
        "price": price,
        "remarks": "tscheck-3a preview test",
    }
    r = _post(admin, "/bookings", body)
    assert r.status_code in (200, 201), r.text
    STATE["booking_id"] = r.json()["id"]
    STATE["booking_number"] = r.json().get("booking_number")
    STATE["flat"] = f["flat_number"]
    print("CREATED", STATE)


# GET /agreement returns p5_first card
def test_02_card_is_p5_first(admin):
    r = requests.get(
        f"{BASE}/bookings/{STATE['booking_id']}/agreement", headers=admin, timeout=30
    )
    assert r.status_code == 200, r.text
    c = r.json()
    print(
        "CARD",
        {
            k: c[k]
            for k in (
                "rule",
                "status",
                "p5_net_paise",
                "p5_billed_paise",
                "account_billed_paise",
                "cap_paise",
                "held_paise",
                "can_ask_full_p5",
                "can_override",
                "agreement_value_paise",
            )
        },
    )
    assert c["rule"] == "p5_first"
    assert c["status"] == "Not ready"
    assert c["account_billed_paise"] <= c["cap_paise"]
    assert c["can_ask_full_p5"] is True
    assert c["can_override"] is True
    STATE["card"] = c


# Ask for full P5: preview → raise → 409 ALREADY_ASKED
def test_03_ask_p5_preview_raise_and_repeat(admin):
    bid, c = STATE["booking_id"], STATE["card"]
    due = (date.today() + timedelta(days=7)).isoformat()
    p = _post(
        admin, f"/bookings/{bid}/agreement/ask-p5", {"due_date": due, "preview": True}
    )
    assert p.status_code == 200, p.text
    pj = p.json()
    assert (
        pj["preview"] is True
        and pj["cash_paise"] == c["p5_net_paise"] - c["p5_billed_paise"]
        and pj["account_paise"] == 0
    )
    assert pj["due_date"] == due
    past = _post(
        admin,
        f"/bookings/{bid}/agreement/ask-p5",
        {"due_date": "2020-01-01", "preview": True},
    )
    assert past.status_code == 422, past.text
    r = _post(admin, f"/bookings/{bid}/agreement/ask-p5", {"due_date": due})
    assert r.status_code == 200, r.text
    assert r.json().get("demand_number")
    STATE["p5_bill"] = r.json()["demand_number"]
    r2 = _post(admin, f"/bookings/{bid}/agreement/ask-p5", {"due_date": due})
    assert r2.status_code == 409, r2.text
    assert r2.json()["code"] in ("ALREADY_ASKED", "NOTHING_TO_RAISE"), r2.text
    print("second ask code:", r2.json()["code"])
    c2 = requests.get(
        f"{BASE}/bookings/{bid}/agreement", headers=admin, timeout=30
    ).json()
    assert (
        c2["p5_billed_paise"] == c2["p5_net_paise"] and c2["can_ask_full_p5"] is False
    )


# Upload a kind=agreement paper
def test_04_upload_agreement_paper(admin):
    data = b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n"
    init = _post(
        admin,
        "/uploads/init",
        {
            "filename": "tscheck-3a-agreement.pdf",
            "size": len(data),
            "kind": "agreement",
            "entity_type": "booking",
            "entity_id": STATE["booking_id"],
            "booking_id": STATE["booking_id"],
        },
    )
    assert init.status_code == 201, init.text
    uid = init.json()["id"]
    pr = requests.put(
        f"{BASE}/uploads/{uid}/parts/1",
        data=data,
        headers={**admin, "X-Part-Sha256": hashlib.sha256(data).hexdigest()},
        timeout=30,
    )
    assert pr.status_code in (200, 201, 204), pr.text
    comp = _post(admin, f"/uploads/{uid}/complete", {})
    assert comp.status_code == 201, comp.text
    j = comp.json()
    STATE["file_id"] = j.get("id") or (j.get("file") or {}).get("id")
    assert STATE["file_id"], j


# Gate: non-owner 409 P5_LEFT, non-owner w/ reason 403, admin override accepted
def test_05_gate_and_override(admin, sales):
    bid = STATE["booking_id"]
    body = {"signed_on": date.today().isoformat(), "paper_file_ids": [STATE["file_id"]]}
    r = _post(sales, f"/bookings/{bid}/agreement", body)
    print("sales no reason", r.status_code, r.text[:200])
    assert r.status_code == 409 and r.json()["code"] == "P5_LEFT"
    r = _post(
        sales, f"/bookings/{bid}/agreement", {**body, "override_reason": "tscheck"}
    )
    print("sales with reason", r.status_code, r.text[:200])
    assert r.status_code == 403 and r.json()["code"] == "P5_LEFT"
    r = _post(admin, f"/bookings/{bid}/agreement", body)
    assert r.status_code == 409 and r.json()["code"] == "P5_LEFT"
    r = _post(admin, f"/bookings/{bid}/agreement", {**body, "paper_file_ids": []})
    assert r.status_code == 422
    held = requests.get(
        f"{BASE}/bookings/{bid}/agreement", headers=admin, timeout=30
    ).json()["held_paise"]
    pv = _post(
        admin,
        f"/bookings/{bid}/agreement",
        {**body, "override_reason": "tscheck-3a override", "preview": True},
    )
    assert pv.status_code == 200, pv.text
    print("override preview", pv.json(), "held", held)
    r = _post(
        admin,
        f"/bookings/{bid}/agreement",
        {**body, "override_reason": "tscheck-3a override"},
    )
    assert r.status_code == 200, r.text
    print("override save", r.json())
    assert r.json()["status"] == "Signed (override)"
    c = requests.get(
        f"{BASE}/bookings/{bid}/agreement", headers=admin, timeout=30
    ).json()
    assert c["status"] == "Signed (override)" and c["held_paise"] == 0
    again = _post(
        admin, f"/bookings/{bid}/agreement", {**body, "override_reason": "again"}
    )
    assert again.status_code == 409


# Registration after signing
def test_06_registration(admin):
    bid = STATE["booking_id"]
    reg = {
        "registered_on": date.today().isoformat(),
        "registration_no": "TSCHECK-3A-REG",
        "stamp_duty": 12345.5,
        "registration_fee": 3000,
        "paid_by": "Customer",
    }
    r = _post(admin, f"/bookings/{bid}/agreement/registration", reg)
    assert r.status_code == 200, r.text
    c = requests.get(
        f"{BASE}/bookings/{bid}/agreement", headers=admin, timeout=30
    ).json()
    assert c["status"] == "Registered"
    assert (
        c["agreement"]["stamp_duty_paise"] == 1234550
        and c["agreement"]["registration_fee_paise"] == 300000
    )


# Agreement desk JSON / xlsx / pdf
def test_07_desk(admin):
    r = requests.get(f"{BASE}/bookings/agreement-desk/list", headers=admin, timeout=60)
    assert r.status_code == 200, r.text
    d = r.json()
    assert set(d["counts"]) == {
        "Not ready",
        "Ready for agreement",
        "Signed",
        "Registered",
        "Signed (override)",
    }
    assert isinstance(d["held_total_paise"], int) and d["items"]
    print("counts", d["counts"], "held_total", d["held_total_paise"], "n", d["total"])
    rr = requests.get(
        f"{BASE}/bookings/agreement-desk/list?status=Ready%20for%20agreement",
        headers=admin,
        timeout=60,
    ).json()
    assert any(i["booking_number"] == "BK-2627-3284" for i in rr["items"])
    assert all(i["status"] == "Ready for agreement" for i in rr["items"])
    x = requests.get(
        f"{BASE}/bookings/agreement-desk/list?format=xlsx", headers=admin, timeout=60
    )
    assert (
        x.status_code == 200
        and x.content[:2] == b"PK"
        and "spreadsheet" in x.headers["content-type"]
    )
    p = requests.get(
        f"{BASE}/bookings/agreement-desk/list?format=pdf", headers=admin, timeout=60
    )
    assert p.status_code == 200 and p.content[:4] == b"%PDF"


# Demo bookings read-only status checks + old proportional booking
def test_08_demo_status(admin):
    want = {
        "BK-2627-3284": "Ready for agreement",
        "BK-2627-3285": "Signed",
        "BK-2627-3286": "Registered",
        "BK-2627-3290": "Signed (override)",
        "BK-2627-3289": "Not ready",
    }
    d = requests.get(
        f"{BASE}/bookings/agreement-desk/list", headers=admin, timeout=60
    ).json()
    by = {i["booking_number"]: i for i in d["items"]}
    for bn, st in want.items():
        assert bn in by, bn
        print(bn, by[bn]["status"], by[bn]["held_paise"], by[bn]["rule"])
        assert by[bn]["status"] == st
    assert by["BK-2627-3289"]["held_paise"] == 207505000
    old = by.get("BK-2526-3223") or next(
        (i for i in d["items"] if i["rule"] == "proportional"), None
    )
    print("old", old and {k: old[k] for k in ("rule", "status", "held_paise")})
    assert old and old["rule"] == "proportional" and old["held_paise"] == 0


# Second booking with a large P5 so P5 is not fully billed — Ask for full P5 flow
def test_10_ask_p5_on_large_p5_booking(admin):
    x = uuid.uuid4().hex[:6]
    phone = "90001" + str(int(x, 16) % 100000).zfill(5)
    r = _post(
        admin,
        "/customers",
        {
            "full_name": f"tscheck-3a-{x}",
            "phone": phone,
            "email": f"tscheck3a{x}@example.com",
        },
    )
    assert r.status_code in (200, 201), r.text
    cid = r.json()["id"]
    c = requests.get(
        f"{BASE}/flat-cost?project_id={SGH}", headers=admin, timeout=30
    ).json()
    f = [
        f
        for f in c["items"]
        if f.get("status") == "Available" and f.get("ready") and not f.get("booking_id")
    ][-1]
    t = f["totals"]
    p5 = int(t["total"] * 0.8)
    price = {
        "discount_mode": "total",
        "discount_total": 0,
        "p5": p5,
        "locked": {
            "flat_value": t["flat"],
            "parking": t["parking"],
            "maintenance": t["maintenance"],
            "others_total": t["others_total"],
        },
    }
    r = _post(
        admin,
        "/bookings",
        {
            "flat_id": f["id"],
            "customer_id": cid,
            "booking_date": date.today().isoformat(),
            "price": price,
            "remarks": "tscheck-3a preview test 2",
        },
    )
    assert r.status_code in (200, 201), r.text
    bid = r.json()["id"]
    print("CREATED2", cid, bid, r.json().get("booking_number"), f["flat_number"])
    card = requests.get(
        f"{BASE}/bookings/{bid}/agreement", headers=admin, timeout=30
    ).json()
    print(
        "CARD2",
        {
            k: card[k]
            for k in (
                "rule",
                "status",
                "p5_net_paise",
                "p5_billed_paise",
                "account_billed_paise",
                "cap_paise",
                "held_paise",
                "can_ask_full_p5",
            )
        },
    )
    assert card["rule"] == "p5_first" and card["can_ask_full_p5"] is True
    due = (date.today() + timedelta(days=7)).isoformat()
    p = _post(
        admin, f"/bookings/{bid}/agreement/ask-p5", {"due_date": due, "preview": True}
    )
    assert p.status_code == 200, p.text
    pj = p.json()
    print("PREVIEW", pj)
    assert (
        pj["preview"] is True
        and pj["cash_paise"] == card["p5_net_paise"] - card["p5_billed_paise"]
        and pj["account_paise"] == 0
    )
    assert (
        _post(
            admin,
            f"/bookings/{bid}/agreement/ask-p5",
            {"due_date": "2020-01-01", "preview": True},
        ).status_code
        == 422
    )
    r = _post(admin, f"/bookings/{bid}/agreement/ask-p5", {"due_date": due})
    assert r.status_code == 200, r.text
    print("RAISED", r.json())
    r2 = _post(admin, f"/bookings/{bid}/agreement/ask-p5", {"due_date": due})
    print("SECOND", r2.status_code, r2.json().get("code"))
    assert r2.status_code == 409 and r2.json()["code"] in (
        "ALREADY_ASKED",
        "NOTHING_TO_RAISE",
    )
    c2 = requests.get(
        f"{BASE}/bookings/{bid}/agreement", headers=admin, timeout=30
    ).json()
    assert (
        c2["p5_billed_paise"] == c2["p5_net_paise"] and c2["can_ask_full_p5"] is False
    )
    # signed booking from test_05 refuses ask-p5
    if STATE.get("booking_id"):
        r3 = _post(
            admin,
            f"/bookings/{STATE['booking_id']}/agreement/ask-p5",
            {"due_date": due, "preview": True},
        )
        print("ASK on signed", r3.status_code, r3.json().get("code"))
        assert r3.status_code == 409
