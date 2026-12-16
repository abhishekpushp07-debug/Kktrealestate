from conftest import login
from _r1 import run
ORDER=['exec','money','loan','inventory','collections','dues','advances','towers','customers','definitions']
def test_run_everything():
    d = run(login("admin@kkt.in"))
    assert [k for k in d["sections"] if k in ORDER] == ORDER, list(d["sections"])
    assert d["scope"] and d["as_of"] and all(t["ok"] for t in d["ties"]), d["ties"]
    assert d["ms"] <= 300, d["ms"]
def test_ageing_heat_matches_dues():
    s = run(login("admin@kkt.in"))["sections"]
    heat_total = sum(v for h in s["dues"]["heat"] for k, v in h.items() if k != "tower" and v)
    overdue = sum(r["total_due"] for r in s["customers"]["regular"]+s["customers"]["family"] if (r.get("days_overdue") or 0) > 0)
    assert overdue == 0 or heat_total > 0, f"ageing heat all zero while overdue balance={overdue}"
