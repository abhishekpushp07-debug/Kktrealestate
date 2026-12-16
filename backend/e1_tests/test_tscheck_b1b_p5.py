# ruff: noqa: F403, F405
import json, re
from _b1b import *
def test_account_only_no_p5_and_cva_gated():
    u = ulogin("accounts.ao@kkt.in")
    for k in ("FIN-1", "FIN-2"):
        r = u.post(f"/powerful/fin/{k}", json={"filters": {}}, timeout=180); assert r.status_code == 200
        s = json.dumps(r.json()); assert r.json()["account_only"] is True and not re.search(r"\bP5\b", s), k
    r = u.get("/reports/v3/customer-status", params={"page_size": 5}); assert r.status_code == 200
    assert "cash_received_paise" not in r.text and "cash_balance_paise" not in r.text
    assert classic(u, "cash-vs-account") == 403 and u.get("/reports/cash-vs-account").status_code == 403
    t = tree(admin())
    cva = [n for n in walk(t["tree"]) if "cash-vs-account" in n["id"]]
    assert all(not n["see"] and not n["change"] for n in cva), cva
