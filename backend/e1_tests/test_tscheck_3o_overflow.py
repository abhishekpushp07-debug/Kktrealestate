"""JRN-359: ₹1 Cr, P5 ₹60 L / Account ₹40 L, P5-first, unagreed: 64 % no remark; 70 % Account ₹6 L + ₹6,000 with remark; 80 % ₹10 L + ₹10,000."""
from _h3o_scn import scenario, REMARK, L
from _h3o import client, ok


def tot(b): return sum(x["p5"] for x in b.values()), sum(x["acc"] for x in b.values())


def test_overflow_after_p5_fully_billed():
    s = scenario(); sn = s["snap"]
    assert tot(sn["64"]) == (60 * L, 4 * L) and all(x["remark"] is None for x in sn["64"].values()), sn["64"]
    b70 = sn["70"][4]
    assert (b70["p5"], b70["acc"], b70["gst"], b70["remark"]) == (0, 6 * L, 6_000_00, REMARK), b70
    assert tot(sn["70"]) == (60 * L, 10 * L)
    b80 = sn["80"][5]
    assert (b80["p5"], b80["acc"], b80["gst"], b80["remark"]) == (0, 10 * L, 10_000_00, REMARK), b80
    assert tot(sn["80"]) == (60 * L, 20 * L)
    c = client(); A = s["Ash"]["id"]
    for path in (f"/bookings/{A}", f"/bookings/{A}/schedule", f"/bookings/{A}/agreement", f"/bookings/{A}/ledger"):
        r = c.get(path); assert r.status_code == 200 and "Held until agreement" not in r.text and "held_until" not in r.text, path
