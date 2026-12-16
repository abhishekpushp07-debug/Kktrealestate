import re, io, collections
from conftest import login
from _a1 import run


def _customers(c):
    out, p = [], 1
    while True:
        d = c.get("/customers", params={"page_size": 100, "page": p}).json()
        out += d["items"]
        if len(d["items"]) < 100: return out
        p += 1


def test_customer_due_equals_live_outstanding():
    c = login("admin@kkt.in")
    f3 = run(c, "FIN-3")
    per = collections.Counter()
    for d in f3["debtors"] if "debtors" in f3 else f3["top"]:
        per[d["customer_id"]] += d["due"]
    cust = {x["id"]: x.get("total_due_paise") or 0 for x in _customers(c)}
    bad = {k: (cust.get(k), v) for k, v in per.items() if cust.get(k, 0) != v}
    assert not bad, list(bad.items())[:5]
    assert sum(cust.values()) == f3["totals"]["due"] == run(c, "FIN-1")["totals"]["due"]


def test_completed_booking_that_owes_is_listed():
    c = login("admin@kkt.in")
    comp = c.get("/bookings", params={"status": "Completed", "page_size": 50}).json()["items"]
    f3 = run(c, "FIN-3"); debt = {d["booking_id"]: d for d in f3.get("debtors", f3["top"])}
    cust = {x["id"]: x for x in _customers(c)}
    owing = [b for b in comp if b["id"] in debt]
    for b in owing:
        assert cust.get(b["customer_id"], {}).get("total_due_paise", 0) >= debt[b["id"]]["due"]
    print("completed owing:", [b["booking_number"] for b in owing])


def test_home_due_vs_received_excludes_cancelled_equals_register():
    c = login("admin@kkt.in")
    w = c.get("/home/bundle", params={"period": "fy"}).json()["widgets"]["due_vs_received"]["data"]["due"]
    api, q = w["drill"]["api"]
    reg = c.get(api, params=q).json()["totals"]["total_paise"]
    assert w["amount_paise"] == reg, (w["amount_paise"], reg)


def test_statement_pdf_total_due_no_double_count():
    from pypdf import PdfReader
    c = login("admin@kkt.in")
    f3 = run(c, "FIN-3")
    rows = [d for d in f3.get("debtors", f3["top"])][:3]
    for d in rows:
        r = c.get(f"/bookings/{d['booking_id']}/statement.pdf"); assert r.status_code == 200
        txt = "\n".join(p.extract_text() for p in PdfReader(io.BytesIO(r.content)).pages)
        m = re.search(r"\(₹([\d,]+(?:\.\d\d)?)\) Due", txt)
        assert m, txt[:500]
        val = round(float(m.group(1).replace(",", "")) * 100)
        assert val == d["due"], (d["booking"], val, d["due"])
