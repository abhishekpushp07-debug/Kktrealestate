"""JRN-311: Sales blocked; Owner/Super Admin override with reason → Signed (override), flagged, audited."""
from conftest import login
from _h3a import booking, card, post, upload, TODAY
def test_override():
    c, s = login("admin@kkt.in"), login("sales@kkt.in")
    b = booking(c, "override", None)
    paper = upload(c, b)
    body = {"signed_on": TODAY, "mode": "In person", "paper_file_ids": [paper]}
    assert post(s, f"/bookings/{b['id']}/agreement", {**body, "override_reason": "tscheck"}).status_code == 403
    assert post(c, f"/bookings/{b['id']}/agreement", body).status_code == 409  # no reason → still blocked
    r = post(c, f"/bookings/{b['id']}/agreement", {**body, "override_reason": "tscheck-3a owner allowed"})
    assert r.status_code == 200 and r.json()["status"] == "Signed (override)", r.text
    row = next(x for x in c.get("/bookings/agreement-desk/list").json()["items"] if x["booking_id"] == b["id"])
    assert row["status"] == "Signed (override)" and row["p5_left_paise"] > 0
    a = c.get("/audit-logs", params={"entity_id": b["id"]})
    assert a.status_code == 200 and "override" in a.text, a.text[:300]
