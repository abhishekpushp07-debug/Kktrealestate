import uuid, re
from _h3j import SGH, NEFT, TODAY, P5_MODE, admin, free_flat, book

def test_three_receipts_no_gap():
    c = admin()
    a0 = c.get("/doc-series/audit").json()
    f = free_flat(c, SGH, need_cost=True); b = book(c, f["id"], "series", {"p5": 2000000})
    bank = c.get("/master/bank-accounts").json()["items"][0]["id"]
    H = lambda: {"Idempotency-Key": f"tscheck-{uuid.uuid4().hex}"}
    nums = []
    for mode in ("bank", "bank", "p5"):
        body = {"booking_id": b["id"], "amount": 1000, "payment_date": TODAY, "allocation": "auto", "remarks": "tscheck-r0-series"}
        if mode == "bank":
            body.update(payment_mode_id=NEFT, payment_category="Account", bank_account_id=bank,
                        instrument={"number": "TSCHK" + uuid.uuid4().hex[:6], "date": TODAY})
        else: body.update(payment_mode_id=P5_MODE)
        r = c.post("/payments", headers=H(), json=body); assert r.status_code == 201, r.text
        m = c.get(f"/payments/{r.json()['id']}/document/meta").json(); nums.append(m["number"])
    inv = [int(n.split("/")[-1]) for n in nums if "/INV/" in n]; p5 = [n for n in nums if n.startswith("P5/")]
    assert len(inv) == 2 and inv[1] == inv[0] + 1, nums
    assert inv[0] == a0["series"]["invoice/2627"]["count"] + 1, (nums, a0)
    assert p5 and int(p5[0].split("/")[-1]) == a0["series"]["p5/2627"]["count"] + 1, (nums, a0)
    a1 = c.get("/doc-series/audit").json()
    assert a1["broken"] == [] and all(s["consecutive"] for s in a1["series"].values()), a1
