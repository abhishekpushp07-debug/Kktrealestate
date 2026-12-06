"""JRN-309: Agreement done → Signed, one catch-up bill = held + GST due signed+7, signed private paper link, idempotent."""
import datetime as dt
from conftest import login
from _h3a import booking, card, bills, pay, post, upload, TODAY
def test_agreement_done_catch_up():
    c = login("admin@kkt.in")
    b = booking(c, "done", "3ADEMO90")
    cd = card(c, b["id"]); held = cd["held_paise"]; assert held > 0
    r = pay(c, b["id"], cd["p5_left_paise"] / 100); assert r.status_code in (200, 201), r.text
    assert card(c, b["id"])["status"] == "Ready for agreement"
    paper = upload(c, b)
    body = {"signed_on": TODAY, "mode": "In person", "executed_at": "Patna office", "witness1": "tscheck W1", "witness2": "tscheck W2", "paper_file_ids": [paper]}
    pv = post(c, f"/bookings/{b['id']}/agreement", {**body, "preview": True}); assert pv.status_code == 200, pv.text
    assert pv.json()["catch_up_account_paise"] == held
    n0 = len([d for d in bills(c, b["id"])["demands"] if not d.get("voided")])
    r = post(c, f"/bookings/{b['id']}/agreement", body); assert r.status_code == 200, r.text
    assert r.json()["status"] == "Signed"
    ds = [d for d in bills(c, b["id"])["demands"] if not d.get("voided")]
    cu = [d for d in ds if d["installment_name"] == "Catch-up at agreement"]
    assert len(cu) == 1 and cu[0]["account_demand_paise"] == held
    assert cu[0]["due_date"] == (dt.date.today() + dt.timedelta(days=7)).isoformat()
    gst = next(o for o in bills(c, b["id"])["other_charges"] if o["code"] == "AGR_GST")
    assert abs(gst["demanded_paise"] - gst["total_paise"] * card(c, b["id"])["account_billed_paise"] / b["account_agreed_paise"]) <= 100  # rupee rounding
    assert c.get(f"/bookings/{b['id']}/demands/{cu[0]['id']}/letter.pdf").status_code == 200
    again = post(c, f"/bookings/{b['id']}/agreement", body); assert again.status_code in (200, 409), again.text
    assert len([d for d in bills(c, b["id"])["demands"] if not d.get("voided")]) == len(ds)
    f = c.get("/files", params={"entity_type": "booking", "entity_id": b["id"], "kind": "agreement"}); assert f.status_code == 200, f.text
    open("/tmp/tscheck_3a_files.json", "w").write(f.text)
    fid = f.json()["items"][0]["id"]
    u = c.get(f"/files/{fid}/url"); assert u.status_code == 200, u.text
    url = u.json().get("url") or ""
    assert "sig" in url.lower() or "token" in url.lower() or "expires" in url.lower(), u.text[:300]
    open("/tmp/tscheck_3a_url.txt", "w").write(u.text)
    assert card(c, b["id"])["held_paise"] == 0
