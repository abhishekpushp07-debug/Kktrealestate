import pymongo
def test_methods(api):
    j = api.post("/universal/reports/method-analysis", json={"filters": {}}).json()
    assert j["code"] == "R1-PM"
    R = j["receipts"]
    assert sum(m["amount"] for m in j["methods"]) == sum(r["amount"] for r in R)
    p = j["period"]
    col = api.get("/reports/collections-v2", params={"from_date": p["from"], "to_date": p["to"]}).json()
    assert col["totals"]["total_paise"] == sum(m["amount"] for m in j["methods"])
    db = pymongo.MongoClient("mongodb://localhost:27017")["test_database"]
    posted = {d["receipt_number"]: d.get("posted_at") or d["created_at"] for d in db.payments.find({"receipt_number": {"$in": [r["receipt_number"] for r in R]}}, {"receipt_number":1,"posted_at":1,"created_at":1})}
    bad = []
    for r in R:
        after = posted.get(r["receipt_number"], "") >= "2026-11-22T05:11"
        doc = r.get("document") or ""
        if after and ("before" in doc or not doc): bad.append(r["receipt_number"])
        if not after and doc != "— (before invoice series)": bad.append(("pre", r["receipt_number"], doc))
    assert not bad, bad[:10]
