from conftest import login
from _a1 import run
UNS = "Not yet scheduled — no planned date"
def test_fin5_forecast_no_invented_dates():
    c = login("admin@kkt.in"); d = run(c, "FIN-5"); f1 = run(c, "FIN-1")["totals"]; t = d["totals"]
    assert d["name"] == "Forecast"
    assert t["billed"] == f1["due"] and t["expected"] == f1["notbilled"]
    assert sum(m["billed"] for m in d["months"]) == t["billed"]
    assert sum(m["expected"] for m in d["months"]) == t["expected"]
    uns = [m for m in d["months"] if m["bucket"] == UNS][0]
    assert uns["expected"] == t["unscheduled"] and 1.7e9 < t["unscheduled"] < 2.1e9  # ~₹1.9 Cr (paise)
    # every dated stage entry has a real basis, never an invented one
    dated = [s for s in d["stages"] if s.get("date")]
    assert all(s.get("basis") for s in dated), [s for s in dated if not s.get("basis")][:3]
    print(sorted({s.get("basis") for s in d["stages"]}))
