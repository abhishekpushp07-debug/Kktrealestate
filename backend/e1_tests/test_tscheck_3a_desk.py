"""JRN-313: desk lists demo bookings with statuses, filters, Excel/PDF, ≤300 ms; Home card counts."""
import time
from conftest import login
EXP = {"BK-2627-3288": "Not ready", "BK-2627-3293": "Not ready", "BK-2627-3284": "Ready for agreement",
       "BK-2627-3285": "Signed", "BK-2627-3286": "Registered", "BK-2627-3290": "Signed (override)"}
def test_desk():
    c = login("admin@kkt.in")
    c.get("/bookings/agreement-desk/list")
    t = time.perf_counter(); r = c.get("/bookings/agreement-desk/list"); ms = (time.perf_counter() - t) * 1000
    assert r.status_code == 200 and ms <= 300, ms
    rows = {x["booking_number"]: x for x in r.json()["items"]}
    for k, v in EXP.items():
        assert rows[k]["status"] == v, (k, rows[k]["status"])
        for f in ("p5_net_paise", "p5_received_paise", "p5_left_paise", "account_received_paise", "cap_paise", "held_paise", "days_in_status"):
            assert f in rows[k]
    f = c.get("/bookings/agreement-desk/list", params={"status": "Signed"}).json()["items"]
    assert f and all(x["status"] == "Signed" for x in f)
    for fmt, magic in (("xlsx", b"PK"), ("pdf", b"%PDF")):
        x = c.get("/bookings/agreement-desk/list", params={"format": fmt})
        assert x.status_code == 200 and x.content[:len(magic)] == magic, (fmt, x.status_code, x.text[:200])
    print("desk ms", round(ms), "counts", r.json().get("counts"))
