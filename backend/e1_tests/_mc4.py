"""MC4 shared helpers: ONE Standard English tscheck company created via sign-up (cached, rerun-safe),
with a tscheck project/tower/flats priced at Rs 45,00,000 and tscheck customers."""
import os, sys, json, random
from datetime import date
from pathlib import Path

sys.path.insert(0, "/app/backend")
from pymongo import MongoClient  # noqa: E402
from tools.lab.mc3_seed import Api, sink, _device, items  # noqa: E402

BASE = "http://localhost:8001"
DB = MongoClient("mongodb://localhost:27017").test_database
CACHE = Path(__file__).with_name("tscheck_mc4_company.json")
PIN = "730518"
TAG = "TSC4"


def company():
    if CACHE.exists():
        c = json.loads(CACHE.read_text())
    else:
        suf = random.randint(1000, 9999)
        c = {"name": f"tscheck Epsilon {suf}", "phone": "98765" + str(random.randint(10000, 99999)),
             "email": f"owner.eps{suf}@kkt-test.invalid", "pin": PIN}
        a = Api(BASE)
        import httpx
        for _ in range(10):
            digits = str(random.randint(1000, 9999))
            if httpx.get(BASE + "/api/signup/code", params={"name": c["name"], "digits": digits}).json().get("available"):
                break
        st = a.call("POST", "/signup/start", {"company_name": c["name"], "state": "Bihar",
                                              "full_name": f"tscheck Epsilon Owner {suf}", "phone": c["phone"],
                                              "email": c["email"], "pin": PIN, "pin_confirm": PIN, "digits": digits},
                    hdr=_device())
        assert st, "signup start failed"
        v = a.call("POST", "/signup/verify", {"request_id": st["request_id"], "code": sink(DB, c["email"])})
        assert v, "signup verify failed"
        co = DB.companies.find_one({"name": c["name"]}) or {}
        c["code"] = co.get("company_code")
        CACHE.write_text(json.dumps(c))
    import time, httpx
    a = Api(BASE)
    tf = CACHE.with_suffix(".tok")
    if tf.exists() and time.time() - tf.stat().st_mtime < 600:
        a.tok = tf.read_text().strip()
        if httpx.get(BASE + "/api/auth/me", headers={"Authorization": "Bearer " + a.tok}).status_code == 200:
            c["cid"] = DB.companies.find_one({"company_code": c["code"]})["id"]
            return c, a
    for _ in range(6):
        r = httpx.post(BASE + "/api/auth/staff/login", json={"code": c["code"], "phone": c["phone"], "pin": c["pin"]}, timeout=60)
        if r.status_code != 429:
            break
        time.sleep(int(r.json().get("retry_after", 10)) + 1)
    assert r.status_code == 200, "owner login failed " + r.text[:200]
    a.tok = r.json()["access_token"]
    tf.write_text(a.tok)
    c["cid"] = DB.companies.find_one({"company_code": c["code"]})["id"]
    return c, a


def setup(a, cid):
    """Project + tower of 10 flats (1000 sqft x 4500 = 45,00,000) + 4 customers + plan. Idempotent."""
    plans = {p["code"]: p for p in items(a.call("GET", "/master/payment-plans", page_size=50))}
    plan = plans.get(f"{TAG}PL") or a.call("POST", "/master/payment-plans", {
        "name": "tscheck MC4 plan", "code": f"{TAG}PL", "installments": [
            {"seq": 1, "name": "On booking", "percent": 20, "trigger_type": "ON_BOOKING", "due_days": 15},
            {"seq": 2, "name": "Possession", "percent": 80, "trigger_type": "ON_DATE", "trigger_date": "2099-01-01",
             "due_days": 15}]})
    proj = next((p for p in items(a.call("GET", "/projects")) if p["code"] == f"{TAG}P"), None) or a.call(
        "POST", "/projects", {"name": "tscheck MC4 Heights", "code": f"{TAG}P"})
    nblk = DB.blocks.count_documents({"company_id": cid, "project_id": proj["id"]})
    nfree = DB.flats.count_documents({"company_id": cid, "project_id": proj["id"], "status": "Available"})
    if not nblk or nfree < 10:
        ft = items(a.call("GET", "/master/flat-types"))
        ft = ft[0] if ft else a.call("POST", "/master/flat-types", {"name": "tscheck 2BHK", "code": f"{TAG}2B",
                                                                     "bhk": 2, "default_saleable_sqft": 1000})
        bt = items(a.call("GET", "/master/block-types"))[0]
        blk = a.call("POST", "/blocks", {
            "project_id": proj["id"], "block_type_id": bt["id"], "name": f"tscheck MC4 Tower {nblk + 1}", "code": f"{TAG}T{nblk + 1 if nblk else ''}",
            "floors": 5, "flats_per_floor": 5, "floor_start": 1, "numbering_pattern": "{block}-{floor}{pos2}",
            "position_flat_types": [{"position": k, "flat_type_id": ft["id"]} for k in range(1, 6)],
            "rate_per_sqft": 4500})
        a.call("POST", "/payment-plan-assignments", {"payment_plan_id": plan["id"], "project_id": proj["id"],
                                                     "block_id": blk["id"], "is_default": True})
        for f in items(a.call("GET", "/flats", block_id=blk["id"], page_size=50)):
            a.call("PATCH", f"/flats/{f['id']}/pricing", {"saleable_sqft": 1000, "pricing_mode": "rate",
                                                         "rate_per_sqft": 4500, "version": f["version"]})
    for f in items(a.call("GET", "/flats", project_id=proj["id"], page_size=100)):
        cur = a.call("GET", f"/flat-cost/{f['id']}") or {}
        if f.get("status") == "Available" and not cur.get("ready"):
            a.call("PUT", f"/flat-cost/{f['id']}", {"flat": {"mode": "per_sqft", "rate": 4500},
                                                   "version": cur.get("version")})
    custs = [x for x in items(a.call("GET", "/customers", page_size=50)) if x["full_name"].startswith("tscheck")]
    for i in range(len(custs), 6):
        a.call("POST", "/customers", {"full_name": f"tscheck MC4 Buyer {i + 1}",
                                      "phone": f"9{random.randint(10**8, 10**9 - 1)}"})
    custs = [x for x in items(a.call("GET", "/customers", page_size=50)) if x["full_name"].startswith("tscheck")]
    banks = items(a.call("GET", "/master/bank-accounts"))
    if not banks:
        a.call("POST", "/master/bank-accounts", {"bank_name": "State Bank of India", "account_name": "tscheck MC4",
                                                 "account_number": "39900012345", "ifsc": "SBIN0001234",
                                                 "is_default": True})
    return plan, proj, custs


def free_flat(a, proj):
    fl = [f for f in items(a.call("GET", "/flats", project_id=proj["id"], page_size=100)) if f.get("status") == "Available"]
    assert fl, "no free tscheck flat left"
    return random.choice(fl)


def book(a, plan, proj, cust, cash=500000, choice="ignore"):
    f = free_flat(a, proj)
    card = {"discount_mode": "total", "discount_total": 0, "p5": cash, "cash_in_agreement": choice}
    return a.call("POST", "/bookings", {"flat_id": f["id"], "customer_id": cust["id"], "payment_plan_id": plan["id"],
                                        "booking_date": str(date.today()), "price": card})


if __name__ == "__main__":
    c, a = company()
    plan, proj, custs = setup(a, c["cid"])
    from tools.lab.mc3_seed import ERRORS
    print(json.dumps({k: c[k] for k in ("name", "code", "phone")}), len(custs), ERRORS[:5])
