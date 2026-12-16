"""JRN-1011: booking + NEFT payment + receipt/statement/allotment PDFs in a tester company (never KKT)."""
import uuid, random, datetime as dt
from _r12a import ts7101, ts7202, items

def _pick():
    for c in (ts7101(), ts7202()):
        fl = [f for f in items(c.get("/flats", params={"status": "Available", "limit": 100}).json()) if f.get("bookable")]
        if fl: return c, fl[0]
    return None, None

def _own_booking():
    # re-run path: tester flats are all booked; reuse a booking THIS test created earlier (tscheck-r12a customer)
    for c in (ts7101(), ts7202()):
        for b in items(c.get("/bookings", params={"limit": 100}).json()):
            if str(b.get("customer_name", "")).startswith("tscheck-r12a-") and b.get("status") != "Cancelled":
                return c, b
    raise AssertionError("no Available flat and no own tscheck-r12a booking")

def test_booking_payment_pdfs():
    c, f = _pick()
    if f is None:
        c, bk = _own_booking(); print("reusing own booking", bk.get("booking_number"))
    else:
        bk = _book(c, f)
    _pay_and_pdfs(c, bk)

def _book(c, f):
    cu = c.post("/customers", json={"full_name": f"tscheck-r12a-{uuid.uuid4().hex[:5]}", "phone": "9" + str(random.randint(100000000, 999999999))})
    assert cu.status_code in (200, 201), cu.text[:300]
    r = c.post("/bookings", json={"flat_id": f["id"], "customer_id": cu.json()["id"], "booking_date": dt.date.today().isoformat(), "price": {"p5": 0}})
    assert r.status_code in (200, 201), r.text[:400]
    bk = r.json(); print("booking", bk.get("booking_number"), bk["id"]); return bk

def _pay_and_pdfs(c, bk):
    modes = {m["code"]: m["id"] for m in items(c.get("/master/payment-modes").json())}
    bank = items(c.get("/master/bank-accounts").json())[0]["id"]
    p = c.post("/payments", json={"booking_id": bk["id"], "amount": 10000, "payment_date": dt.date.today().isoformat(),
               "payment_mode_id": modes["NEFT_RTGS"], "payment_category": "Account", "bank_account_id": bank,
               "instrument": {"number": "TSCHECKR12A" + uuid.uuid4().hex[:6].upper(), "bank_name": "SBI"}, "allocation": "auto"}, headers={"Idempotency-Key": str(uuid.uuid4())})
    assert p.status_code in (200, 201), p.text[:400]
    pid = p.json()["id"]; print("payment", p.json().get("receipt_number"), pid)
    for path in (f"/payments/{pid}/receipt.pdf", f"/bookings/{bk['id']}/statement.pdf", f"/bookings/{bk['id']}/allotment.pdf"):
        d = c.get(path)
        print(path, d.status_code, d.headers.get("content-type"), len(d.content))
        assert d.status_code == 200 and "application/pdf" in d.headers.get("content-type", "") and d.content[:4] == b"%PDF", (path, d.status_code, d.text[:200])
