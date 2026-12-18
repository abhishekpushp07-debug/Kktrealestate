"""JRN-1014 (WPF): TS7101 Owner cannot read KKT booking/customer/flat by id."""
from _r12a import kkt, ts7101, items

def test_cross_company_reads_refused():
    a = kkt("admin@kkt.in"); t = ts7101()
    b = items(a.get("/bookings", params={"limit": 5}).json())[0]
    f = items(a.get("/flats", params={"limit": 5}).json())[0]
    for path, rid, marker in ((f"/bookings/{b['id']}", b["id"], b.get("booking_number")),
                              (f"/customers/{b['customer_id']}", b["customer_id"], b.get("customer_name")),
                              (f"/flats/{f['id']}", f["id"], f.get("flat_number"))):
        r = t.get(path)
        print(path, r.status_code, r.text[:120])
        assert r.status_code in (403, 404), r.text[:200]
        assert rid not in r.text and (not marker or marker not in r.text)
