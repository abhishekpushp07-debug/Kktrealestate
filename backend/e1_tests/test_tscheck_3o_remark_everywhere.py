"""JRN-360: remark on schedule, portal schedule, demand-letter PDF (with ₹); alert + count on the Agreement desk."""
import io, httpx, pytest, pypdfium2 as pdfium
from _h3o_scn import scenario, REMARK
from _h3o import client, ok, BASE


def test_remark_and_alert():
    s = scenario(); c = client(); A = s["Ash"]["id"]
    sch = {i["seq"]: i.get("remark") for i in ok(c.get(f"/bookings/{A}/schedule"))["items"]}
    assert sch[4] == REMARK and sch[5] == REMARK and sch[3] is None, sch
    d70 = s["snap"]["70"][4]["id"]
    pdf = c.get(f"/bookings/{A}/demands/{d70}/letter.pdf"); assert pdf.status_code == 200 and pdf.content[:4] == b"%PDF"
    doc = pdfium.PdfDocument(io.BytesIO(pdf.content))
    text = " ".join(doc[i].get_textpage().get_text_range() for i in range(len(doc))).replace("\r", " ").replace("\n", " ")
    assert REMARK in text and "₹" in text, text[:800]
    desk = ok(c.get("/bookings/agreement-desk/list"))
    row = next(i for i in desk["items"] if i["booking_id"] == A)
    assert row["account_billed_above_cap"] and any(a["code"] == "ACCOUNT_BEYOND_CAP" and a["text"] == "Account billing beyond 10 % — agreement pending" for a in row["alerts"]), row
    assert desk["account_beyond_cap_count"] >= 1
    cred = ok(c.post(f"/customers/{s['Ash']['customer_id']}/portal/enable"))
    pc = httpx.Client(base_url=BASE, timeout=30, headers={"X-Rate-Limit-Bypass": "kkt-test-bypass-local"})
    r = pc.post("/portal/auth/login", json={"phone": cred["login_phone"], "password": cred["temporary_password"]})
    if r.status_code == 404:
        pytest.skip("portal off")
    pc.headers["Authorization"] = "Bearer " + ok(r)["access_token"]
    newpw = "Tscheck@3o-" + cred["temporary_password"][-4:] + "x9"
    ok(pc.post("/portal/auth/change-password", json={"current_password": cred["temporary_password"], "new_password": newpw}))
    r = pc.post("/portal/auth/login", json={"phone": cred["login_phone"], "password": newpw})
    pc.headers["Authorization"] = "Bearer " + ok(r)["access_token"]
    items = ok(pc.get(f"/portal/bookings/{A}/schedule"))["items"]
    assert {i["seq"]: i.get("remark") for i in items}[4] == REMARK, items
