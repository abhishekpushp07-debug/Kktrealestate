# BKS1: Active bookings order is identical across page sizes; test-lineage rows last.
import re
TEST = re.compile(r"test|tscheck", re.I)

def _page(api, ps):
    r = api.get("/bookings", params={"status": "Active", "page_size": ps, "sort": "-booking_date"})
    assert r.status_code == 200, r.text[:200]
    return r.json()["items"]

def test_order_stable_across_page_sizes(api):
    a, b = _page(api, 10), _page(api, 24)
    assert [x["id"] for x in a] == [x["id"] for x in b[:10]]
    # non-test rows first, desc by date; test rows after
    flags = [bool(TEST.search(x.get("customer_name") or "")) for x in b]
    assert flags == sorted(flags), list(zip([x["booking_number"] for x in b], flags))
    real = [x["booking_date"] for x in b if not TEST.search(x.get("customer_name") or "")]
    assert real == sorted(real, reverse=True)
