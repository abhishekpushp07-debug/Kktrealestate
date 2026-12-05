from conftest import login
from _a1 import run, drill
def test_refunds_owed_drill():
    c = login("admin@kkt.in"); t = run(c, "FIN-1")["totals"]
    rows = drill(c, "FIN-1", "flow", "refund")["rows"]
    s = sum(r.get("refund", r.get("_sort", 0)) for r in rows)
    assert s == t["refunds_owed"], (s, t["refunds_owed"], rows[:1])
    hit = [r for r in rows if "3886" in str(r)]
    assert hit and t["refunds_owed"] == 280134100 and "B-304" in str(hit[0]) and "Madhu" in str(hit[0])
def test_home_loan_october():
    c = login("admin@kkt.in"); f = dict(from_date="2026-10-01", to_date="2026-10-31")
    t = run(c, "FIN-2", **f)["totals"]; assert t["loan"] == 192071600
    rows = drill(c, "FIN-2", "mode", "LOAN_DISBURSEMENT", **f)["rows"]
    assert rows and sum(r["amount"] for r in rows) == t["loan"], rows[:1]
