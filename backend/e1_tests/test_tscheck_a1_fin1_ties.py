from conftest import login
from _a1 import run
def test_fin1_ties_to_ledger():
    d = run(login("admin@kkt.in"), "FIN-1"); t = d["totals"]
    assert t["billed"] == 51817287400 and t["due"] == 13659479200, (t["billed"], t["due"])
    assert d["ties_ok"], d["ties"]
    for k in ("billed", "received", "due", "deal"):
        assert sum(x[k] for x in d["towers"]) == t[k], k
    assert "refunds_owed" in t
def test_meta_lists_fin():
    m = login("admin@kkt.in").get("/powerful/meta").json()
    assert [r["code"] for r in m["reports"] if r["ready"]] == ["FIN-1", "FIN-2", "FIN-3"]
