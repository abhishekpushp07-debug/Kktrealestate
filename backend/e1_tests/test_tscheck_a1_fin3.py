from conftest import login
from _a1 import run, drill
def test_fin3_total_and_90plus():
    c = login("admin@kkt.in"); d = run(c, "FIN-3")
    assert d["totals"]["due"] == run(c, "FIN-1")["totals"]["due"]
    assert sum(x["amount"] for x in d["bands"]) == d["totals"]["due"]
    b = {x["band"]: x for x in d["bands"]}["90+"]
    assert b["n"] == 11 and 1350000000 < b["amount"] < 1400000000, b
    rows = drill(c, "FIN-3", "band", "90+")["rows"]
    assert abs(sum(r["open"] for r in rows) - b["amount"]) <= 100, (sum(r["open"] for r in rows), b["amount"])
    vj = [r for r in rows if r["customer"] == "Vikash Jha" and r["flat"] == "B-601"]
    assert vj and "DM-2627-24988" in {r["bill"] for r in vj}, vj[:3]
    cu = d["debtors"][0]
    for k in ("oldest_bill", "oldest_age", "last_payment", "next_due", "phone", "agreement"): assert k in cu, k
