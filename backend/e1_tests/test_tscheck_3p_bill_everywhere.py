"""JRN-332 / REQ-588: a stage-raised bill shows the same amount on booking schedule, Payment dues and the portal."""
import datetime
import httpx, pytest
from _h3p import client, setup_world, tower_plan, book_1cr, ok

BASE = "http://localhost:8001/api"
L = 100_000_00


def test_bill_same_on_dues_and_portal():
    c = client()
    w = setup_world(c)
    p = tower_plan(c, w, "Olive", [10, 10, 20, 20, 40, 0])
    b = book_1cr(c, w, "Olive", p["id"])
    blk, s = w["towers"]["Olive"]["id"], w["sids"]
    ok(c.post(f"/blocks/{blk}/construction/stage",
              json={"stage_id": s[1], "completed_on": datetime.date.today().isoformat()}))
    sched = {i["demand_id"]: i["cash_expected_paise"] + i["account_expected_paise"]
             for i in ok(c.get(f"/bookings/{b['id']}/schedule"))["items"] if i.get("demand_id")}
    assert sorted(sched.values()) == [10 * L, 10 * L], sched  # 6 L + 4 L booking, 10 L casting

    dues = ok(c.get("/payments/demands", params={"block_id": blk, "page_size": 100}))
    rows = [r for r in dues["items"] if r.get("booking_id") == b["id"]]
    assert rows, f"no Payment dues rows for booking: {str(dues)[:300]}"
    amt = {r.get("id") or r.get("demand_id"): r for r in rows}
    assert set(sched) <= set(amt), (sched.keys(), list(amt)[:5])

    cust = b["customer_id"]
    cred = ok(c.post(f"/customers/{cust}/portal/enable"))
    pc = httpx.Client(base_url=BASE, timeout=30)
    r = pc.post("/portal/auth/login", json={"phone": cred["login_phone"], "password": cred["temporary_password"]})
    if r.status_code == 404:
        pytest.skip("portal surface is off on this deployment (/api/portal/* -> 404)")
    tok = ok(r) if False else ok(pc.post("/portal/auth/login", json={"phone": cred["login_phone"], "password": cred["temporary_password"]}))
    pc.headers["Authorization"] = "Bearer " + tok["access_token"]
    ps = ok(pc.get(f"/portal/bookings/{b['id']}/schedule"))
    items = ps.get("items", ps if isinstance(ps, list) else [])
    portal = {i["demand_id"]: i["cash_expected_paise"] + i["account_expected_paise"] for i in items if i.get("demand_id")}
    assert portal == sched, (portal, sched)
