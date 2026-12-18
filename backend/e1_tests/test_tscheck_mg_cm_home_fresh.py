"""MG / CM: a new booking shows on Home (totals + tower counters) within 5 s. Writes only in TS7202."""
import datetime as dt, random, time
import httpx

BASE = "http://localhost:8001/api"


def ts7202():
    r = httpx.post(f"{BASE}/auth/staff/login", json={"code": "TS7202", "phone": "9876572002", "pin": "582913"}, timeout=30)
    assert r.status_code == 200, r.text
    return httpx.Client(base_url=BASE, headers={"Authorization": "Bearer " + r.json()["access_token"]}, timeout=60)


def snap(c, block_id):
    j = c.get("/dashboard/home").json()
    blk = None
    for p in j["projects"]:
        for b in p.get("blocks", []):
            if b.get("block_id") == block_id:
                blk = b
    return j["totals"]["bookings"], j["totals"]["agreement_paise"], (blk or {}).get("units", {}).get("available")


def test_booking_reflects_on_home_within_5s_twice():
    c = ts7202()
    lat = []
    for rnd in range(2):
        flats = [f for f in c.get("/flats", params={"status": "Available", "limit": 100}).json()["items"] if f.get("bookable")]
        assert flats, "no available TS7202 flat"
        f = random.choice(flats)
        b0, a0, av0 = snap(c, f["block_id"])
        cu = c.post("/customers", json={"full_name": f"tscheck-mg-cm buyer {random.randint(1000,9999)}",
                                        "phone": "9" + str(random.randint(100000000, 999999999))})
        assert cu.status_code in (200, 201), cu.text
        av = f["price"]
        r = c.post("/bookings", json={"flat_id": f["id"], "customer_id": cu.json()["id"], "booking_date": dt.date.today().isoformat(),
                                      "price": {"p5": 0}})
        assert r.status_code in (200, 201), r.text
        t0 = time.time()
        av = r.json()["agreement_value"]
        print("booked", r.json()["booking_number"], f.get("flat_number") or f["id"], av)
        seen = None
        while time.time() - t0 < 8:
            b1, a1, av1 = snap(c, f["block_id"])
            if b1 == b0 + 1 and a1 == a0 + round(av * 100) and av1 == (av0 or 0) - 1:
                seen = time.time() - t0
                break
            time.sleep(0.25)
        print(f"round {rnd + 1}: before {b0}/{a0}/{av0} after {b1}/{a1}/{av1} seen_after={seen}")
        assert seen is not None and seen <= 5, (b0, a0, av0, b1, a1, av1)
        lat.append(round(seen, 2))
    print("latencies", lat)
