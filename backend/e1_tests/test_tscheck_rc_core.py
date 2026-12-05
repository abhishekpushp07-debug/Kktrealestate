"""RC 2026-11-23 regression: booking price model, P5 rules, docs, security. Fixtures: tscheck-rc-* customers on scratch project YE."""
import re, uuid, random, httpx
from conftest import BASE
from _h3j import YE, TODAY, P5_MODE, NEFT, admin, free_flat

COST = {"flat": {"mode": "fixed", "amount": 8500000}, "parking": {"mode": "fixed", "amount": 500000},
        "maintenance": {"mode": "fixed", "amount": 200000}, "others": []}
H = lambda: {"Idempotency-Key": f"tscheck-rc-{uuid.uuid4().hex}"}
seq = lambda n: int(re.search(r"(\d+)$", n).group(1))


def _cust(c):
    r = c.post("/customers", json={"full_name": f"tscheck-rc-{uuid.uuid4().hex[:5]}", "phone": "9" + str(random.randint(10**8, 10**9 - 1))})
    assert r.status_code in (200, 201), r.text
    return r.json()


def _latest(c):
    return seq(c.get("/payments", params={"limit": 1, "sort": "-receipt_number"}).json()["items"][0]["receipt_number"])


def test_uncosted_flat_refused():
    c = admin(); f = free_flat(c, YE, need_cost=False); cu = _cust(c)
    r = c.post("/bookings", json={"flat_id": f["id"], "customer_id": cu["id"], "booking_date": TODAY, "price": {"p5": 1000000}})
    assert r.status_code == 409 and r.json().get("code") == "COST_NOT_SET", r.text
    assert "Set this flat's cost in Masters" in r.text, r.text


def test_booking_payments_docs():
    c = admin(); f = free_flat(c, YE)
    assert c.put(f"/flat-cost/{f['id']}", json=COST).status_code == 200
    cu = _cust(c)
    r = c.post("/bookings", json={"flat_id": f["id"], "customer_id": cu["id"], "booking_date": TODAY, "price": {"p5": 5000000}})
    assert r.status_code == 201, r.text
    b = r.json(); bk = c.get(f"/bookings/{b['id']}").json()
    pr = bk["three_totals"]
    tav, tp5, tdv = pr.get("total_agreement_value"), pr.get("total_p5"), pr.get("total_deal_value")
    assert tdv and tdv == tav + tp5, pr
    open("/tmp/tscheck_rc_booking.txt", "w").write(f"{b['id']} {b['booking_number']}")
    # small P5 payment -> P5 lines only
    r0 = _latest(c)
    r = c.post("/payments", headers=H(), json={"booking_id": b["id"], "amount": 50, "payment_date": TODAY,
               "payment_mode_id": P5_MODE, "allocation": "auto", "remarks": "tscheck-rc"})
    assert r.status_code == 201, r.text
    p5 = r.json(); assert seq(p5["receipt_number"]) == r0 + 1, (r0, p5["receipt_number"])
    assert all(a["kind"] != "OTHER_CHARGE" and a["category"] == "Cash" for a in p5["allocations"]), p5["allocations"]
    # forced P5 to account line refused
    g = next(o for o in bk["other_charges"] if o.get("line_id"))
    r = c.post("/payments", headers=H(), json={"booking_id": b["id"], "amount": 50, "payment_date": TODAY, "payment_mode_id": P5_MODE,
               "against": "OTHER_CHARGE", "other_charge_line_id": g["line_id"], "remarks": "tscheck-rc"})
    assert r.status_code == 422 and r.json()["code"] == "P5_NOT_FOR_ACCOUNT", r.text
    # bank payment -> Account/GST, number +1
    bank = c.get("/master/bank-accounts").json()["items"][0]["id"]
    r = c.post("/payments", headers=H(), json={"booking_id": b["id"], "amount": 50, "payment_date": TODAY, "payment_mode_id": NEFT,
               "payment_category": "Account", "bank_account_id": bank, "allocation": "auto",
               "instrument": {"number": "TSRC" + uuid.uuid4().hex[:6], "date": TODAY}, "remarks": "tscheck-rc"})
    assert r.status_code == 201, r.text
    acc = r.json(); assert seq(acc["receipt_number"]) == seq(p5["receipt_number"]) + 1
    assert all(a["category"] != "Cash" for a in acc["allocations"]), acc["allocations"]
    m_acc = c.get(f"/payments/{acc['id']}/document/meta").json(); m_p5 = c.get(f"/payments/{p5['id']}/document/meta").json()
    assert "INV/2627" in str(m_acc), m_acc
    assert "P5/2627" in str(m_p5), m_p5
    for p in (acc, p5):
        d = c.get(f"/payments/{p['id']}/document"); assert d.status_code == 200 and d.content[:4] == b"%PDF"
    open("/tmp/tscheck_rc_payments.txt", "w").write(f"{p5['id']} {acc['id']} {m_p5} {m_acc}")
    assert c.get("/doc-series/audit").json()["broken"] == []


def test_security_spot():
    bid = open("/tmp/tscheck_rc_booking.txt").read().split()[0]
    for path in (f"/bookings/{bid}", "/files", "/universal/books/x1/file", "/universal/hub-figures"):
        r = httpx.get(BASE + path, timeout=15)
        assert r.status_code == 401, (path, r.status_code)
    r = httpx.post(f"{BASE}/auth/login", json={"email": "admin@kkt.in", "password": "Kkt@12345"}, headers={"Host": "www.billpe.com"}, timeout=15)
    assert r.status_code in (401, 403) and "DEMO_LOGIN_DISABLED" in r.text, r.text
