from conftest import login
from _r1 import run, SGH, TA
F = {"projects":[SGH],"towers":[TA],"customer_type":["Regular"],"overdue_days":30}
def test_filters_combine_and_match_customer_status():
    c = login("admin@kkt.in"); d = run(c, F)
    sc = d["scope"]
    for w in ["Shree Ganesh Heights","Tower A","Regular","30 days"]: assert w in sc, sc
    rows = d["sections"]["customers"]["regular"] + d["sections"]["customers"]["family"]
    assert rows and all(r["tower"]=="Tower A" and r["customer_type"]=="Regular" and r["days_overdue"]>30 for r in rows)
    out = {x["_link"].split("/")[-1]: x for x in c.get("/reports/outstanding-v2", params={"project_id":SGH,"block_id":TA}).json()["rows"]}
    for r in rows:
        assert out[r["booking_id"]]["outstanding_paise"] == r["total_due"], (r["booking_number"], r["total_due"])
def test_flat_type_filter_exists():
    meta = login("admin@kkt.in").get("/universal/meta").json()
    assert any(k in meta["options"] for k in ("flat_types","flat_type","bhk")), list(meta["options"])
