"""JRN-1013 (PAY1/WPF2a): a one-project user cannot clear/pay records of another project. Ids read via all-projects readers."""
from _r12a import kkt, ts7202, items
SGH = "8e4ef80c-0ce8-4fe6-8c46-7b552afe0d8a"

def test_clear_other_project_payment_refused():
    a = kkt("admin@kkt.in"); pa = kkt("projectadmin@kkt.in")
    pays = [p for p in items(a.get("/payments", params={"limit": 100}).json()) if p.get("project_id") != SGH]
    assert pays, "no non-SGH payment in KKT"
    p = pays[0]; before = a.get(f"/payments/{p['id']}").json()
    r = pa.post(f"/payments/{p['id']}/clear", json={"cleared_on": "2026-12-01"}, headers={"Idempotency-Key": "tscheck-r12a-x1-" + p["id"]})
    print("clear", p.get("project_code"), p.get("receipt_number"), r.status_code, r.text[:200])
    assert r.status_code in (403, 404), r.text[:300]
    after = a.get(f"/payments/{p['id']}").json()
    assert after.get("status") == before.get("status") and after.get("version") == before.get("version")

def test_pay_other_project_refund_refused():
    # KKT holds refunds only in SGH, so the only other-project refund available is a tester-company one (TS7202 Q02H1)
    pa = kkt("projectadmin@kkt.in"); t = ts7202()
    rf = items(t.get("/refunds", params={"limit": 100}).json())
    assert rf, "no refund in TS7202"
    x = rf[0]
    r = pa.post(f"/refunds/{x['id']}/pay", json={"paid_on": "2026-12-01", "amount": 1}, headers={"Idempotency-Key": "tscheck-r12a-x2-" + x["id"]})
    print("refund pay", x.get("project_code"), r.status_code, r.text[:200])
    assert r.status_code in (403, 404), r.text[:300]
    again = [y for y in items(t.get("/refunds", params={"limit": 100}).json()) if y["id"] == x["id"]][0]
    assert again.get("status") == x.get("status")
