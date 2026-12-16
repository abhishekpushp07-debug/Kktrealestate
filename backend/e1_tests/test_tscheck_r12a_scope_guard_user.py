"""JRN-1013 strengthened: r12e2e.scope user (Q02H1 only, has clear/pay rights) gets 404 on Q02H2 money writes; rows stay Pending."""
import httpx, uuid
from _r12a import B, ts7202, items
PAY = "940beb07-c205-4d39-b831-25b5e6b0d763"; RF = "248fa704-c167-4539-9668-15664a1e4bb5"; Q02H2 = "865079ee-7a88-456e-b725-bf5c2e1b14bd"

def scoped():
    r = httpx.post(B + "/auth/login", json={"email": "r12e2e.scope@tscheck.in", "password": "R12e2e@Scope1"}, timeout=30)
    assert r.status_code == 200, r.text[:200]
    return httpx.Client(base_url=B, headers={"Authorization": "Bearer " + r.json()["access_token"]}, timeout=60)

def test_scope_guard_404_and_still_pending():
    s = scoped(); t = ts7202()
    r1 = s.post(f"/payments/{PAY}/clear", json={"cleared_on": "2026-12-01"}, headers={"Idempotency-Key": "tscheck-r12a-sg-pay-" + uuid.uuid4().hex})
    print("clear", r1.status_code, r1.text[:150]); assert r1.status_code == 404, r1.text[:300]
    r2 = s.post(f"/refunds/{RF}/pay", json={"paid_date": "2026-12-01", "mode": "NEFT", "reference": "tscheck-r12a-sg"}, headers={"Idempotency-Key": "tscheck-r12a-sg-rf-" + uuid.uuid4().hex})
    print("pay", r2.status_code, r2.text[:150]); assert r2.status_code == 404, r2.text[:300]
    p = t.get(f"/payments/{PAY}"); assert p.status_code == 200, p.text[:200]
    print("payment", p.json().get("receipt_number"), p.json().get("status")); assert str(p.json().get("status")).lower() == "pending"
    rf = [x for x in items(t.get("/refunds", params={"project_id": Q02H2}).json()) if x["id"] == RF]
    assert rf, "refund not visible to all-projects reader"
    print("refund", rf[0].get("refund_number"), rf[0].get("status")); assert str(rf[0].get("status")).lower() == "pending"
