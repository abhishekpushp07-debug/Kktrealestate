"""Phase 3O shared fixtures: an isolated tscheck-3o project / towers / stages (never touches Veena Vatika)."""
import datetime, json, uuid
import httpx

BASE = "http://localhost:8001/api"


def pw():
    for l in open("/app/backend/.env"):
        if l.startswith("DEMO_PASSWORD="):
            return l.split("=", 1)[1].strip().strip('"')


_C = {}


def client(email="admin@kkt.in"):
    if email in _C:
        return _C[email]
    r = httpx.post(f"{BASE}/auth/login", json={"email": email, "password": pw()}, timeout=30)
    assert r.status_code == 200, r.text
    _C[email] = httpx.Client(base_url=BASE, headers={"Authorization": "Bearer " + r.json()["access_token"]}, timeout=60)
    return _C[email]


def ok(r, *codes):
    assert r.status_code in (codes or (200, 201)), (r.request.method, str(r.request.url), r.status_code, r.text[:400])
    return r.json()


def idem():
    return {"Idempotency-Key": str(uuid.uuid4())}


def setup_world(c, towers=("Olive",), stage_plan=True, flats=2):
    u = uuid.uuid4().hex[:4].upper()
    pid = ok(c.post("/projects", json={"name": f"tscheck-3o-PRJ-{u}", "code": f"T3O{u}"}))["id"]
    rt = ok(c.get("/master/room-types", params={"page_size": 50}))["items"][0]["id"]
    ft = ok(c.post("/master/flat-types", json={"name": f"tscheck-3o-FT-{u}", "code": f"T3OFT{u}", "bhk": 3,
                                                "rooms": [{"room_type_id": rt, "label": "Hall", "length_ft": 20, "width_ft": 20}],
                                                "default_saleable_sqft": 1000}))["id"]
    bt = ok(c.get("/master/block-types"))["items"][0]["id"]
    st = {s["code"]: s for s in ok(c.get("/master/construction-stages", params={"page_size": 200}))["items"]}
    sids = [st["BOOKING"]["id"]]
    for n in ["Casting", "Slab1", "Slab2", "Slab3", "Slab4"]:
        sids.append(ok(c.post("/master/construction-stages",
                              json={"name": f"tscheck-3o-{n}-{u}", "code": f"T3O{n.upper()}{u}"}))["id"])
    out = {"u": u, "pid": pid, "ft": ft, "sids": sids, "towers": {}}
    for t in towers:
        b = ok(c.post("/blocks", json={"project_id": pid, "block_type_id": bt, "name": f"tscheck-3o-{t}-{u}",
                                       "code": f"{t[0]}{u}", "floors": 1, "flats_per_floor": flats, "floor_start": 1,
                                       "numbering_pattern": "{block}-{floor}{pos2}",
                                       "position_flat_types": [{"position": i, "flat_type_id": ft} for i in range(1, flats + 1)]}))
        rec = {"id": b["id"], "name": b["name"]}
        if stage_plan:
            rec["sp"] = ok(c.post("/stage-plans", json={"name": f"{t} stage plan", "display_name": f"{t} stage plan",
                                                        "project_id": pid, "block_id": b["id"], "stage_ids": sids}))["id"]
        rec["flats"] = [f["id"] for f in ok(c.get("/flats", params={"block_id": b["id"]}))["items"]]
        ok(c.post("/flats/bulk-edit", json={"flat_ids": rec["flats"], "saleable_sqft": 1000}))
        out["towers"][t] = rec
    return out


def tower_plan(c, w, tower, pcts, name=None):
    t = w["towers"][tower]
    r = c.post("/tower-payment-plans", json={"project_id": w["pid"], "plans": [
        {"block_id": t["id"], "name": name or f"tscheck-3o-{tower} CLP {w['u']}",
         "rows": [{"stage_id": s, "percent": p} for s, p in zip(w["sids"], pcts)]}]})
    return ok(r)["items"][0]


def customer(c, tag="cust"):
    return ok(c.post("/customers", json={"full_name": f"tscheck-3o {tag} {uuid.uuid4().hex[:4]}",
                                         "phone": "9" + str(uuid.uuid4().int)[:9]}))


def book_1cr(c, w, tower, plan_id, flat_idx=0):
    fid = w["towers"][tower]["flats"][flat_idx]
    ok(c.put(f"/flat-cost/{fid}", json={"flat": {"mode": "fixed", "amount": 10000000}}))
    cid = customer(c)["id"]
    body = {"flat_id": fid, "customer_id": cid, "booking_date": datetime.date.today().isoformat(),
            "payment_plan_id": plan_id,
            "price": {"p5": 6000000, "locked": {"flat_value": 10000000, "parking": 0, "maintenance": 0, "others_total": 0}}}
    return ok(c.post("/bookings", json=body, headers=idem()))
