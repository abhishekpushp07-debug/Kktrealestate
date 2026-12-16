"""Phase 3I helpers: Server-Timing parsing and booking lookup by customer + flat."""
import re, uuid, datetime as dt

CASH_MODE_NAME = "Cash"


def st(r):
    m = re.search(r"total;dur=([\d.]+)", r.headers.get("server-timing", ""))
    return float(m.group(1)) if m else None


def find_booking(api, name, flat):
    it = api.get("/bookings", params={"search": name, "limit": 50}).json()["items"]
    for b in it:
        fl = api.get(f"/flats/{b['flat_id']}")
        code = str(fl.json()) if fl.status_code == 200 else ""
        if b["customer_name"] == name and b["status"] != "Cancelled" and f"'{flat}'" in code:
            return b
    raise AssertionError(f"booking {name} {flat} not found")


def cash_mode(api):
    d = api.get("/master/payment-modes").json()
    d = d["items"] if isinstance(d, dict) else d
    return [m["id"] for m in d if m["name"] == CASH_MODE_NAME][0]


def post_cash(api, booking_id, amount, tag):
    r = api.post("/payments", headers={"Idempotency-Key": str(uuid.uuid4())}, json={
        "booking_id": booking_id, "amount": amount, "payment_date": dt.date.today().isoformat(),
        "payment_mode_id": cash_mode(api), "allocation": "auto",
        "remarks": f"tscheck-{tag}-{uuid.uuid4().hex[:6]}"})
    assert r.status_code in (200, 201), r.text
    return r.json()


def reverse(api, pid):
    r = api.post(f"/payments/{pid}/reverse", json={"reason": "tscheck cleanup reversal"})
    assert r.status_code in (200, 201), r.text
    return r


def surfaces(api, b):
    """Return per-surface (bills, received, balance) in paise for one booking."""
    bid, cid = b["id"], b["customer_id"]
    out = {}
    card = [x for x in api.get("/bookings", params={"search": b["customer_name"], "limit": 50}).json()["items"] if x["id"] == bid]
    o = [x for x in api.get("/reports/v3/outstanding", params={"customer": cid}).json()["rows"] if x["booking_id"] == bid][0]
    cs = [x for x in api.get("/reports/v3/customer-status", params={"customer": cid}).json()["rows"] if x["booking_id"] == bid][0]
    cva = [x for x in api.get("/reports/v3/cash-vs-account", params={"customer": cid}).json()["rows"] if x["booking_id"] == bid][0]
    out["outstanding"] = o
    out["customer_status"] = cs
    out["cash_vs_account"] = cva
    out["card"] = card[0]["card"] if card else None
    out["c360"] = api.get(f"/customers/{cid}/summary").json()
    return out
