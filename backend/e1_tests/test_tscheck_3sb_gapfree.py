"""Phase 3SB: refused payments burn no number; valid payment gets next receipt + tax invoice; series audit clean.
Fixture: one tscheck-3j-3sb-gap booking on scratch project YE; one ₹50 NEFT payment."""
import re, uuid
from _h3j import YE, TODAY, P5_MODE, NEFT, admin, free_flat, book

COST = {"flat": {"mode": "fixed", "amount": 8500000}, "parking": {"mode": "fixed", "amount": 500000},
        "maintenance": {"mode": "fixed", "amount": 200000}, "others": []}
H = lambda: {"Idempotency-Key": f"tscheck-3sb-{uuid.uuid4().hex}"}
seq = lambda n: int(re.search(r"(\d+)$", n).group(1))


def _latest(c):
    return seq(c.get("/payments", params={"limit": 1, "sort": "-receipt_number"}).json()["items"][0]["receipt_number"])


def _inv_count(c):
    return c.get("/doc-series/audit").json()["series"]["invoice/2627"]["count"]


def test_refusals_burn_nothing_and_valid_payment_is_next():
    c = admin(); f = free_flat(c, YE)
    assert c.put(f"/flat-cost/{f['id']}", json=COST).status_code == 200
    b = book(c, f["id"], "3sb-gap", {"p5": 5000000})
    bk = c.get(f"/bookings/{b['id']}").json()
    bank = c.get("/master/bank-accounts").json()["items"][0]["id"]
    r0, i0 = _latest(c), _inv_count(c)
    base = {"booking_id": b["id"], "payment_date": TODAY, "remarks": "tscheck-3sb"}
    r = c.post("/payments", headers=H(), json={**base, "amount": 99999999, "payment_mode_id": NEFT, "payment_category": "Account",
               "bank_account_id": bank, "allocation": "manual", "against": "FLAT_VALUE",
               "instrument": {"number": "TS" + uuid.uuid4().hex[:6], "date": TODAY}})
    assert r.status_code == 409 and r.json()["code"] == "BUCKET_EXCEEDS_AGREED", r.text
    g = next(o for o in bk["other_charges"] if o.get("line_id"))
    r = c.post("/payments", headers=H(), json={**base, "amount": 50, "payment_mode_id": P5_MODE, "allocation": "manual",
               "against": "OTHER_CHARGE", "other_charge_line_id": g["line_id"]})
    assert r.status_code == 422 and r.json()["code"] == "P5_NOT_FOR_ACCOUNT", r.text
    r = c.post("/payments", headers=H(), json={**base, "amount": 50, "payment_mode_id": NEFT, "payment_category": "Account",
               "bank_account_id": bank, "allocation": "auto", "instrument": {"number": "TS" + uuid.uuid4().hex[:6], "date": TODAY}})
    assert r.status_code == 201, r.text
    p = r.json()
    open("/tmp/tscheck_3sb_payment.txt", "w").write(f"{p['id']} {p['receipt_number']} {b['booking_number']}")
    assert seq(p["receipt_number"]) == r0 + 1, (r0, p["receipt_number"])
    meta = c.get(f"/payments/{p['id']}/document/meta")
    assert meta.status_code == 200, meta.text
    m = meta.json(); num = m.get("number") or m.get("document_number") or str(m)
    assert "INV/2627" in str(m), m
    assert _inv_count(c) == i0 + 1
    assert seq(re.search(r"INV/2627/\d+", str(m)).group(0)) == i0 + 1, m
    pdf = c.get(f"/payments/{p['id']}/document")
    assert pdf.status_code == 200 and pdf.content[:4] == b"%PDF", pdf.status_code
    assert c.get("/doc-series/audit").json()["broken"] == []


def test_skip_register_has_three_gaps():
    c = admin()
    r = c.get("/audit-logs", params={"action": "numbering.skip_registered", "limit": 50})
    assert r.status_code == 200
    ids = {x["entity_id"] for x in r.json()["items"]}
    want = {"KKT/2627/51367", "KKT/2627/51369", "KKT/2627/51370"}
    assert want <= ids, ids
    for n in want:  # not reused by any receipt
        hit = [p for p in c.get("/payments", params={"search": n, "limit": 5}).json()["items"] if p.get("receipt_number") == n]
        assert hit == [], n
