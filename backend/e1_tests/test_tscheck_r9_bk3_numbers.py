"""R9 / BK3: customer and lead numbers are gap-free in TS7101; a refused save uses no number."""
import random, re
import httpx

BASE = "http://localhost:8001/api"


def ts7101():
    r = httpx.post(f"{BASE}/auth/staff/login", json={"code": "TS7101", "phone": "9876571001", "pin": "582913"}, timeout=30)
    assert r.status_code == 200, r.text
    return httpx.Client(base_url=BASE, headers={"Authorization": "Bearer " + r.json()["access_token"]}, timeout=60)


def seq(n):
    m = re.match(r"^[A-Z]+-\d{4}-(\d{4})$", n or "")
    assert m, n
    return int(m.group(1))


def ph():
    return "9" + str(random.randint(100000000, 999999999))


def num(j, *keys):
    for k in keys:
        if j.get(k):
            return j[k]
    raise AssertionError(j)


def test_customer_numbers_gap_free():
    c = ts7101()
    p = ph()
    r = c.post("/customers", json={"full_name": f"tscheck-r9-cust-{random.randint(1000,9999)}", "phone": p})
    assert r.status_code in (200, 201), r.text
    a = num(r.json(), "customer_code", "code", "customer_number")
    print("first", a)
    assert a.startswith("CUST-")
    bad1 = c.post("/customers", json={"phone": ph()})
    bad2 = c.post("/customers", json={"full_name": "tscheck-r9-dup", "phone": p})
    print("refused", bad1.status_code, bad2.status_code, bad2.text[:150])
    assert 400 <= bad1.status_code < 500
    assert 400 <= bad2.status_code < 500
    r = c.post("/customers", json={"full_name": f"tscheck-r9-cust-{random.randint(1000,9999)}", "phone": ph()})
    assert r.status_code in (200, 201), r.text
    b = num(r.json(), "customer_code", "code", "customer_number")
    print("second", b)
    assert seq(b) == seq(a) + 1, (a, b)


def test_lead_numbers_gap_free():
    c = ts7101()
    p = ph()
    r = c.post("/leads", json={"name": f"tscheck-r9-lead-{random.randint(1000,9999)}", "phone": p})
    assert r.status_code in (200, 201), r.text
    a = num(r.json(), "lead_number", "lead_code", "code")
    print("first", a)
    bad = c.post("/leads", json={"phone": ph()})
    print("refused", bad.status_code, bad.text[:150])
    assert 400 <= bad.status_code < 500
    r = c.post("/leads", json={"name": f"tscheck-r9-lead-{random.randint(1000,9999)}", "phone": ph()})
    assert r.status_code in (200, 201), r.text
    b = num(r.json(), "lead_number", "lead_code", "code")
    print("second", b)
    assert a.startswith("LD-") and seq(b) == seq(a) + 1, (a, b)
