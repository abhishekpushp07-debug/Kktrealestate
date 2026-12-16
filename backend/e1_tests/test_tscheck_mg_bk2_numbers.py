"""MG / BK2: demand, credit note (waiver approval) and site visit numbers are gap-free in TS7101."""
import datetime as dt, random, re
import httpx

BASE = "http://localhost:8001/api"
P1 = "cabf1561-7cdc-494e-8dfb-cac339cd7c47"  # Q01 Heights 1 (TS7101)


def ts7101():
    r = httpx.post(f"{BASE}/auth/staff/login", json={"code": "TS7101", "phone": "9876571001", "pin": "582913"}, timeout=30)
    assert r.status_code == 200, r.text
    return httpx.Client(base_url=BASE, headers={"Authorization": "Bearer " + r.json()["access_token"]}, timeout=60)


def seq(n):
    m = re.search(r"(\d+)$", n or "")
    assert m, n
    return int(m.group(1))


def active_bookings(c):
    items = c.get("/bookings", params={"limit": 50}).json()["items"]
    return [b for b in items if b.get("status") == "Active"]


def test_site_visit_numbers_plus_one():
    c = ts7101()
    nums = []
    for i in range(2):
        d = (dt.date.today() + dt.timedelta(days=random.randint(5, 25))).isoformat()
        r = c.post("/site-visits", json={"project_id": P1, "date": d, "slot_start": random.choice(["10:00", "11:00", "14:00", "15:00"]),
                                           "name": f"tscheck-mg-visit-{random.randint(1000,9999)}", "phone": "9" + str(random.randint(100000000, 999999999))})
        assert r.status_code in (200, 201), r.text
        j = r.json()
        nums.append(j.get("visit_number") or j.get("number"))
    print("visits", nums)
    assert seq(nums[1]) == seq(nums[0]) + 1, nums


def _demand(c, bid, **kw):
    today = dt.date.today()
    body = {"booking_id": bid, "name": f"tscheck-mg-demand-{random.randint(1000,9999)}", "account_amount": 1000,
            "demand_date": today.isoformat(), "due_date": (today + dt.timedelta(days=10)).isoformat()}
    body.update(kw)
    return c.post("/demands/manual", json=body)


def test_demand_numbers_plus_one_and_refused_save_burns_nothing():
    c = ts7101()
    bid = active_bookings(c)[0]["id"]
    nums = []
    for _ in range(2):
        r = _demand(c, bid)
        assert r.status_code in (200, 201), r.text
        j = r.json()
        nums.append(j.get("demand_number") or (j.get("demand") or {}).get("demand_number") or j.get("number"))
    print("demands", nums)
    assert seq(nums[1]) == seq(nums[0]) + 1, nums
    today = dt.date.today()
    bad = _demand(c, bid, due_date=(today - dt.timedelta(days=5)).isoformat())
    print("refused", bad.status_code, bad.text[:200])
    assert bad.status_code == 422, bad.text
    r = _demand(c, bid)
    assert r.status_code in (200, 201), r.text
    j = r.json()
    n3 = j.get("demand_number") or (j.get("demand") or {}).get("demand_number") or j.get("number")
    print("after refusal", n3)
    assert seq(n3) == seq(nums[1]) + 1, (nums, n3)


def test_credit_note_numbers_plus_one():
    c = ts7101()
    bks = active_bookings(c)
    cns = []
    for b in bks:
        if len(cns) == 2:
            break
        r = c.post("/waivers", json={"booking_id": b["id"], "target": {"kind": "share", "share": "Account"}, "amount": 1,
                                       "reason": "tscheck-mg-cn waiver"})
        if r.status_code not in (200, 201):
            print("waiver ask refused", b["booking_number"], r.status_code, r.text[:150])
            continue
        w = r.json()
        if w.get("status") != "Approved":  # Owner asks are self-approved; otherwise approve explicitly
            a = c.post(f"/waivers/{w['id']}/approve")
            assert a.status_code == 200, a.text
            w = a.json()
        print("waiver", w.get("waiver_number"), w.get("status"), w.get("cn_number"))
        cns.append(w.get("cn_number"))
    print("credit notes", cns)
    assert len(cns) == 2, cns
    assert seq(cns[1]) == seq(cns[0]) + 1, cns
