"""JRN-305: Account paid above 10 % before agreement is accepted; rest is advance; info alert; GST invoice issued."""
from conftest import login
from _h3a import booking, card, pay
def test_bank_payment_above_cap():
    c = login("admin@kkt.in")
    b = booking(c, "acct", None)
    cap = card(c, b["id"])["cap_paise"]
    amt = round(cap / 100 * 1.5)  # well above the Account bill + GST
    bank = next(x["id"] for x in c.get("/master/bank-accounts").json()["items"] if x.get("is_active", True))
    r = pay(c, b["id"], amt, "NEFT_RTGS", bank_account_id=bank, instrument={"number": "TSCHK3A305", "bank_name": "SBI"})
    assert r.status_code in (200, 201), r.text
    p = r.json()
    open("/tmp/tscheck_3a_305.json", "w").write(r.text)
    cd = card(c, b["id"])
    assert cd["account_received_paise"] > cd["cap_paise"] and cd["account_above_cap"] is True
    row = next(x for x in c.get("/bookings/agreement-desk/list").json()["items"] if x["booking_id"] == b["id"])
    assert any("Account above 10 %" in a["text"] for a in row["alerts"]), row["alerts"]
    m = c.get(f"/payments/{p['id']}/document/meta").json()
    assert m["series"] == "invoice" and "/INV/" in (m["number"] or ""), m
    adv = [a for a in p["allocations"] if a["kind"] == "ADVANCE"]
    assert adv and all(a["category"] == "Account" for a in adv)
    open("/tmp/tscheck_3a_305_meta.json", "w").write(str(m))
