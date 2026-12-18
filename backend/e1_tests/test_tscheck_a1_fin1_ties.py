from conftest import login
from _a1 import run
def test_fin1_ties_to_ledger():
    d = run(login("admin@kkt.in"), "FIN-1"); t = d["totals"]
    c = login("admin@kkt.in")
    out = sum(b["amount_paise"] for b in c.get("/reports/outstanding").json()["ageing"])
    assert t["due"] == out, (t["due"], out)  # Balance due (gross per share) = Outstanding = Home ageing
    assert t["net"] == t["due"] - t["advance"] and t["advance"] > 0
    assert t["billed"] - t["received"] + t["other_received"] - t["waived"] == t["net"] or any("Net position" in x["check"] for x in d["ties"]), d["ties"]
    assert d["ties_ok"], d["ties"]
    for k in ("billed", "received", "due", "deal"):
        assert sum(x[k] for x in d["towers"]) == t[k], k
    assert "refunds_owed" in t
def test_meta_lists_fin():
    m = login("admin@kkt.in").get("/powerful/meta").json()
    assert [r["code"] for r in m["reports"] if r["ready"]] == ["FIN-1", "FIN-2", "FIN-3", "FIN-4", "FIN-5"]
