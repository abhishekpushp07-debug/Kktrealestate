import hashlib, random, uuid, datetime as dt, httpx
from conftest import BASE, login
SGH = "8e4ef80c-0ce8-4fe6-8c46-7b552afe0d8a"
TOWER_C = "21dca443-0913-4d8f-923f-c23959081b49"
PDF = b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj 2 0 obj<</Type/Pages/Kids[]/Count 0>>endobj\ntrailer<</Root 1 0 R>>\n%%EOF\n"
TODAY = dt.date.today().isoformat()
def idem(): return {"Idempotency-Key": uuid.uuid4().hex}
def post(c, p, body): return c.post(p, json=body, headers=idem())
def plan_id(c, code):
    return next(p["id"] for p in c.get("/master/payment-plans", params={"page_size": 200}).json()["items"] if p.get("code") == code)
def free_flat(c, tower_c=True):
    for f in c.get("/flats", params={"project_id": SGH, "status": "Available", "page_size": 200}).json()["items"]:
        if (tower_c and f["block_id"] != TOWER_C) or (not tower_c and f["block_id"] == TOWER_C) or f.get("booking_id") or not f.get("saleable_sqft"): continue
        t = c.get(f"/flat-cost/{f['id']}").json()
        if t.get("ready"): return f, t["totals"]
    raise AssertionError("no free costed Tower C flat")
def booking(c, slug, plan="3ADEMO50", one_cr=True):
    """plan=None → any non-Tower-C SGH flat on its default plan."""
    cu = post(c, "/customers", {"full_name": f"tscheck-3a-{slug}-{uuid.uuid4().hex[:5]}", "phone": "9" + str(random.randint(100000000, 999999999))})
    assert cu.status_code in (200, 201), cu.text
    f, t = free_flat(c, tower_c=plan is not None)
    locked = {k: t[k] for k in ("parking", "maintenance", "others_total")}
    locked["flat_value"] = t["flat"]
    body = {"flat_id": f["id"], "customer_id": cu.json()["id"], "booking_date": TODAY, 
            "remarks": f"tscheck-3a-{slug}", "price": {"discount_mode": "per_sqft", "discount_rate": 0, "p5": round((t["flat"] + t["parking"]) * 0.6), "locked": locked}}
    if plan: body["payment_plan_id"] = plan_id(c, plan)
    r = post(c, "/bookings", body); assert r.status_code in (200, 201), r.text
    open("/tmp/tscheck_3a_created.txt", "a").write(f"{slug} {r.json()['booking_number']} {r.json()['id']}\n")
    return r.json()
def card(c, bid):
    r = c.get(f"/bookings/{bid}/agreement"); assert r.status_code == 200, r.text; return r.json()
def bills(c, bid):
    r = c.get(f"/bookings/{bid}"); assert r.status_code == 200; return r.json()
def modes(c): return {m["code"]: m["id"] for m in c.get("/master/payment-modes").json()["items"]}
def pay(c, bid, amount, mode="CASH", **kw):
    return post(c, "/payments", {"booking_id": bid, "amount": amount, "payment_date": TODAY, "payment_mode_id": modes(c)[mode], "allocation": "auto", "remarks": "tscheck-3a", **kw})
def upload(c, b):
    init = post(c, "/uploads/init", {"filename": "tscheck-agreement.pdf", "size": len(PDF), "entity_type": "booking", "entity_id": b["id"], "project_id": b["project_id"], "booking_id": b["id"], "kind": "agreement"})
    assert init.status_code in (200, 201), init.text
    r = c.put(f"/uploads/{init.json()['id']}/parts/1", content=PDF, headers={"X-Part-Sha256": hashlib.sha256(PDF).hexdigest(), "Content-Type": "application/octet-stream"})
    assert r.status_code < 300, r.text
    r = post(c, f"/uploads/{init.json()['id']}/complete", {}); assert r.status_code < 300, r.text
    return r.json()["id"]
