from conftest import login
from _a1 import run, drill
def test_asof_and_drill():
    c = login("admin@kkt.in")
    a, b = run(c, "FIN-1", as_of="2026-03-31"), run(c, "FIN-3", as_of="2026-03-31")
    assert a["as_of"] == "2026-03-31" and a["totals"]["billed"] < 51817287400
    assert a["totals"]["due"] == b["totals"]["due"], (a["totals"]["due"], b["totals"]["due"])
    f1 = run(c, "FIN-1"); t = f1["towers"][0]
    rows = drill(c, "FIN-1", "tower", t["tower_id"])["rows"]
    assert rows and all(r.get("booking_id") for r in rows) and sum(r["billed"] for r in rows) == t["billed"]
    assert drill(c, "FIN-2", "mode", "UPI")["rows"]
    assert drill(c, "FIN-3", "band", "0-30")["rows"]
