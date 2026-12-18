"""AP-LC (P28) lifecycle results: reads only, plus schema-refused (422) bodies that write nothing.
Uses /app/mobile/qa/aplc/kit.py (device keys cached in /tmp by `kit.py link owner|nop5`)."""
import sys
import uuid

import pytest

sys.path.insert(0, "/app/mobile/qa/aplc")
import kit  # noqa: E402

ZZ4, ZZ5, ZZ6, ZZ7 = ("65e67e55-2486-4136-b4ba-4d987b0ca8fb", "ca638587-71f5-418e-8001-395935a4ca5d",
                      "3e1bc971-18de-4c81-b4e1-51a2ce8b71e2", "693ac3e7-becb-47aa-989b-6dc6572cf86f")


@pytest.fixture(scope="module", autouse=True)
def keys():
    if not kit.key("owner") or kit.app("GET", "/me")[0] != 200:
        pytest.skip("owner phone not linked (run kit.py link owner)")


def _items(b):
    return b if isinstance(b, list) else (b.get("items") or b.get("refunds") or b.get("waivers") or [])


def test_jrn1104_cancel_refund():
    s, b, _ = kit.app("GET", f"/sales/bookings/{ZZ4}")
    assert s == 200 and b["status"] == "Cancelled"
    s2, w, _ = kit.web("GET", f"/bookings/{ZZ4}")
    assert s2 == 200 and w["status"] == "Cancelled"
    s, r, _ = kit.app("GET", "/sales/refunds")
    s2, wr, _ = kit.web("GET", "/refunds")
    a = [x for x in _items(r) if x.get("refund_number") == "RF-2627-1005"]
    ww = [x for x in _items(wr) if x.get("refund_number") == "RF-2627-1005"]
    assert a and ww and a[0]["status"] == ww[0]["status"] == "Paid", (a[:1], ww[:1])
    s, f, _ = kit.web("GET", f"/flats/{w['flat_id']}")
    assert s == 200 and f["status"] == "Available", f.get("status")


def test_jrn1105_transfer_swap():
    for bid in (ZZ6, ZZ7):
        s, a, _ = kit.app("GET", f"/sales/bookings/{bid}")
        s2, w, _ = kit.web("GET", f"/bookings/{bid}")
        assert s == s2 == 200 and a["status"] == w["status"] == "Active"
        assert a["flat_id"] == w["flat_id"]
        s, f, _ = kit.web("GET", f"/flats/{w['flat_id']}")
        assert s == 200 and f["status"] == "Booked"


def test_jrn1106_waivers():
    s, a, _ = kit.app("GET", f"/sales/waivers?booking_id={ZZ5}")
    s2, w, _ = kit.web("GET", f"/waivers?booking_id={ZZ5}")
    assert s == s2 == 200
    pick = lambda L: {x.get("waiver_number") or x.get("waiver_no"): x["status"] for x in _items(L)}
    pa, pw = pick(a), pick(w)
    assert pa == pw
    assert pa.get("WV-2627-0106") == "Cancelled" and pa.get("WV-2627-0107") == "Approved" and pa.get("WV-2627-0108") == "Rejected", pa


@pytest.mark.parametrize("bid", [ZZ4, ZZ5, ZZ6, ZZ7])
def test_jrn1107_actions_equal_website(bid):
    s, a, _ = kit.app("GET", f"/sales/bookings/{bid}/actions")
    s2, w, _ = kit.web("GET", f"/bookings/{bid}/actions")
    assert s == s2 == 200
    assert a["actions"] == w["actions"], (a["actions"], w["actions"])


def test_jrn1109_schema_refusals_write_nothing():
    before = {b: kit.web("GET", f"/bookings/{b}")[1] for b in (ZZ5, ZZ6)}
    rb = [x for x in _items(kit.web("GET", "/refunds")[1]) if x.get("refund_number") == "RF-2627-1005"][0]
    cases = [(f"/sales/bookings/{ZZ5}/cancel", {"reason": ""}),
             (f"/sales/refunds/{rb['id']}/pay", {}),
             (f"/sales/bookings/{ZZ6}/transfer", {})]
    for path, body in cases:
        s, r, _ = kit.app("POST", path, body, idem="tscheck-aplc-" + uuid.uuid4().hex)
        assert s == 422 and r.get("code") == "VALIDATION_ERROR" and r.get("detail"), (path, s, r)
    for b, old in before.items():
        new = kit.web("GET", f"/bookings/{b}")[1]
        assert (new.get("version"), new.get("updated_at"), new["status"]) == (old.get("version"), old.get("updated_at"), old["status"])
    rb2 = [x for x in _items(kit.web("GET", "/refunds")[1]) if x.get("refund_number") == "RF-2627-1005"][0]
    assert rb2["status"] == rb["status"] and rb2.get("updated_at") == rb.get("updated_at")
