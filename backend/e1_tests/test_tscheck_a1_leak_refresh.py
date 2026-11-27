import json, re
from conftest import login
from _a1 import drill
MARK = "/app/backend/e1_tests/tscheck_a1_receipt.json"
BAD = re.compile(r"p5|cash|counter", re.I)


def test_accounts_ao_no_p5_anywhere():
    c = login("accounts.ao@kkt.in")
    for code in ("FIN-1", "FIN-2", "FIN-3", "FIN-4", "FIN-5"):
        r = c.post(f"/powerful/fin/{code}", json={"filters": {}}); assert r.status_code == 200
        assert r.json()["account_only"] is True and not BAD.search(r.text), (code, BAD.findall(r.text)[:3])
        d = c.post(f"/powerful/fin/{code}/drill", json={"by": "all", "id": None, "filters": {}})
        assert d.status_code == 200 and not BAD.search(d.text), (code, "drill")
    m = c.get("/powerful/meta"); assert m.status_code == 200 and not BAD.search(m.text)


def _ensure_receipt(c):
    """Only ONE tscheck receipt may exist; create it once (FIN-1/2/3/5 compared before/after), else reuse it."""
    import os, uuid, datetime
    from _a1 import run
    if os.path.exists(MARK):
        m = json.load(open(MARK))
        if c.get("/payments", params={"booking_id": m["booking_id"], "page_size": 200}).json()["total"] and \
           any(x["id"] == m["id"] for x in c.get("/payments", params={"booking_id": m["booking_id"], "page_size": 200}).json()["items"]):
            return m, None
    f = {k: run(c, k) for k in ("FIN-1", "FIN-2", "FIN-3", "FIN-5")}
    bk = [d for d in f["FIN-3"]["top"] if d["due"] > 100000][-1]
    body = {"booking_id": bk["booking_id"], "payment_category": "Account", "amount": 1000, "payment_date": datetime.date.today().isoformat(),
            "payment_mode_id": "2c917468-cfc6-4c5a-90fc-bff4262fce59", "remarks": "tscheck-a1-receipt",
            "bank_account_id": c.get("/master/bank-accounts").json()["items"][0]["id"], "instrument": {"number": "tscheck-a1-" + uuid.uuid4().hex[:6]}}
    r = c.post("/payments", json=body, headers={"Idempotency-Key": str(uuid.uuid4())}); assert r.status_code < 300, r.text[:400]
    m = {"id": r.json()["id"], "booking_id": bk["booking_id"], "receipt": r.json().get("receipt_number")}
    json.dump(m, open(MARK, "w"))
    hdr, g = {}, {}
    for k in f:
        rr = c.post(f"/powerful/fin/{k}", json={"filters": {}}); hdr[k] = rr.headers["X-Fin-Rows"]; g[k] = rr.json()["totals"]
    print("X-Fin-Rows after write:", hdr)
    assert g["FIN-1"]["received"] - f["FIN-1"]["totals"]["received"] == 100000
    assert g["FIN-2"]["collected"] - f["FIN-2"]["totals"]["collected"] == 100000
    assert f["FIN-3"]["totals"]["due"] - g["FIN-3"]["due"] == 100000
    assert f["FIN-5"]["totals"]["billed"] - g["FIN-5"]["billed"] == 100000
    for k, h in hdr.items():
        if k == "FIN-2": continue  # FIN-2 is not a per-booking read model (A1-e); 0/0 by design
        rec, read = map(int, h.split("/")); assert 0 < rec <= max(5, read // 10), (k, h)
    return m, hdr


def test_tscheck_receipt_reflected_and_rows_header():
    c = login("admin@kkt.in"); m, _ = _ensure_receipt(c)
    p = [x for x in c.get("/payments", params={"booking_id": m["booking_id"], "page_size": 200}).json()["items"] if x["id"] == m["id"]][0]
    day = p["payment_date"][:10]
    r = c.post("/powerful/fin/FIN-2", json={"filters": {"from_date": day, "to_date": day}})
    assert re.fullmatch(r"\d+/\d+", r.headers["X-Fin-Rows"]), r.headers.get("X-Fin-Rows")
    rows = drill(c, "FIN-2", "flow", "collected", from_date=day, to_date=day)["rows"]
    assert any(m["receipt"] in json.dumps(x) for x in rows), m["receipt"]
    for code in ("FIN-1", "FIN-3", "FIN-5"):
        r = c.post(f"/powerful/fin/{code}", json={"filters": {}})
        rec, read = map(int, r.headers["X-Fin-Rows"].split("/"))
        assert rec <= max(5, read // 10), (code, r.headers["X-Fin-Rows"])
