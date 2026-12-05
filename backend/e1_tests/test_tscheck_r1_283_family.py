from conftest import login
from _r1 import run
def test_family_pages_and_split():
    cu = run(login("admin@kkt.in"))["sections"]["customers"]
    assert "Ajay Malhotra" in [r["customer_name"] for r in cu["family"]]
    assert all(r["customer_type"]=="Regular" for r in cu["regular"])
    L = cu["lines"]; assert {"Regular","Family"} <= set(L)
    allk = [k for k in L if k not in ("Regular","Family")]
    a = L[allk[0]] if allk else None
    assert a, list(L)
    assert L["Regular"]["total_due"]+L["Family"]["total_due"] == a["total_due"]
