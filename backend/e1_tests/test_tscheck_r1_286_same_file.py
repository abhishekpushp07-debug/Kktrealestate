import uuid, time
from _h3j import SGH, P5_MODE, TODAY, admin, free_flat, book as mkbook
from _r1 import book
def test_same_selection_same_file_then_new_receipt():
    c = admin(); f = free_flat(c, SGH, need_cost=True)
    bk = mkbook(c, f["id"], "r1-286", {"p5": 2000000})
    body = {"filters":{"customers":[bk["customer_id"]]}, "sections":["exec","customers"], "format":"pdf"}
    j1, d1, _ = book(c, body)
    t0=time.time(); j2, d2, _ = book(c, body); fast=time.time()-t0
    assert j1["id"] == j2["id"] and d1 == d2 and fast < 3, fast
    r = c.post("/payments", headers={"Idempotency-Key": f"tscheck-{uuid.uuid4().hex}"}, json={"booking_id":bk["id"],"payment_category":"Cash","against":"FLAT_VALUE","amount":50,
        "payment_date":TODAY,"payment_mode_id":P5_MODE,"remarks":"tscheck-r1-286"})
    assert r.status_code == 201, r.text
    j3, d3, _ = book(c, body)
    assert j3["id"] != j1["id"] and d3 != d1
