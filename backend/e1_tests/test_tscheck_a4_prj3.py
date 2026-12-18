import collections
from _a4 import login, ok, classic
def test_pending_per_tower_equals_classic_expected():
    c = login("admin@kkt.in"); j = ok(c, 3); e = collections.Counter()
    for r in classic(c)["rows"]: e[r["tower"]] += r["expected_paise"]
    for t in j["timeline"]: assert sum(s["amount"] for s in t["stages"]) == e[t["tower"]], t["tower"]
    for r in j["table"]: assert "account" in r and "p5" in r and r["amount"] == r["account"] + r["p5"], r
    assert any("Not yet scheduled" in m["month"] for m in j["months"])
