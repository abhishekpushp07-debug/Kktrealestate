"""JRN-307/308: Sales blocked until full P5 (new + old path); Ask for full P5 once; Ready after P5 receipts."""
import datetime as dt
from conftest import login
from _h3a import booking, card, bills, pay, post, upload, TODAY
def test_sales_blocked_then_ask_then_ready():
    c, s = login("admin@kkt.in"), login("sales@kkt.in")
    b = booking(c, "gate", "3ADEMO50")
    paper = upload(c, b)
    left = card(c, b["id"])["p5_left_paise"]
    r = post(s, f"/bookings/{b['id']}/agreement", {"signed_on": TODAY, "mode": "In person", "paper_file_ids": [paper]})
    assert r.status_code == 409 and r.json()["code"] == "P5_LEFT", r.text
    assert "is still to be received — the agreement can be done only after the full P5 is cleared" in r.json()["detail"], r.text
    r = post(s, f"/bookings/{b['id']}/agreement-signed", {"signed_on": TODAY, "paper_file_ids": [paper]})
    assert r.status_code in (403, 409, 422), r.text
    assert card(c, b["id"])["status"] == "Not ready"
    due = (dt.date.today() + dt.timedelta(days=7)).isoformat()
    unbilled = card(c, b["id"])["p5_net_paise"] - card(c, b["id"])["p5_billed_paise"]
    pv = post(c, f"/bookings/{b['id']}/agreement/ask-p5", {"due_date": due, "preview": True})
    assert pv.status_code == 200 and pv.json()["cash_paise"] == unbilled and pv.json()["account_paise"] == 0, pv.text
    n0 = len(bills(c, b["id"])["demands"])
    r = post(c, f"/bookings/{b['id']}/agreement/ask-p5", {"due_date": due}); assert r.status_code == 200, r.text
    ds = bills(c, b["id"])["demands"]; assert len(ds) == n0 + 1
    nb = next(d for d in ds if d["installment_name"] == "P5 balance before agreement")
    assert nb["account_demand_paise"] == 0 and nb["cash_demand_paise"] == unbilled
    lt = c.get(f"/bookings/{b['id']}/demands/{nb['id']}/letter.pdf"); assert lt.status_code == 200 and lt.content[:4] == b"%PDF"
    again = post(c, f"/bookings/{b['id']}/agreement/ask-p5", {"due_date": due})
    assert again.status_code == 409 and again.json()["code"] == "ALREADY_ASKED"
    assert len(bills(c, b["id"])["demands"]) == n0 + 1
    r = pay(c, b["id"], left / 100); assert r.status_code in (200, 201), r.text
    assert card(c, b["id"])["status"] == "Ready for agreement"
