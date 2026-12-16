"""JRN-362: preview == raised bill per stage; existing proportional booking unchanged; reports load without 'Held until agreement'."""
from _h3o_scn import scenario
from _h3o import client, ok


def test_preview_equals_bill_and_nothing_else_changed():
    s = scenario(); c = client()
    for t, final in (("Ash", s["snap"]["A_final"]), ("Elm", s["snap"]["B_final"])):
        for e in [x for x in s["log"] if x["tower"] == t]:
            b = final[e["stage"] + 1]
            assert e["preview"] == {"p5": b["p5"], "acc": b["acc"], "gst": b["gst"]}, (t, e, b)
    p = s.get("prop"); assert p, "no proportional demo booking found"
    assert p["before"]["items"] == p["after"]["items"] and p["bills_before"] == p["bills_after"], p["number"]
    assert any(i.get("demand_id") and i["status"] != "Paid" for i in p["after"]["items"])
    for key in ("customer-status", "outstanding"):
        r = c.get(f"/reports/v3/{key}"); assert r.status_code == 200 and "Held until agreement" not in r.text, key
    r = c.get("/universal/meta"); assert r.status_code == 200 and "Held until agreement" not in r.text
    A = s["Ash"]["id"]
    row = next(x for x in ok(c.get("/reports/v3/outstanding", params={"page_size": 500}))["rows"] if x.get("booking_id") == A)
    open_paise = sum(x["p5"] + x["acc"] + x["gst"] for x in s["snap"]["A_final"].values())
    assert open_paise in [v for v in row.values() if isinstance(v, int)], row
