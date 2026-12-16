import json, os
MARK = "/app/backend/e1_tests/tscheck_a1_receipt.json"
from conftest import login
from _a1 import run, drill
def test_fin4_gst_register():
    for who in ("admin@kkt.in", "accounts.ao@kkt.in"):
        c = login(who); d = run(c, "FIN-4")
        assert d["account_only"] is True and "p5" not in str(d).lower(), who
        t = d["totals"]
        assert t["cgst"] + t["sgst"] + t["igst"] == t["gst"]
        assert sum(i["gst"] for i in d["invoices"]) == t["gst"] == sum(r["gst"] for r in d["rates"])
        mine = [i for i in d["invoices"] if i["receipt"] == json.load(open(MARK))["receipt"]] if os.path.exists(MARK) else []
        seed = [i for i in d["invoices"] if i not in mine]  # exclude this suite's own ₹1,000 tscheck receipt invoice
        assert len(seed) >= 4 and sum(i["gst"] for i in seed) // 100 >= 22162 and [r["rate"] for r in d["rates"]] == [1], (len(seed), [i["receipt"] for i in d["invoices"]])
        assert d["ties_ok"]
        voids = [g for g in d["gaps"] if g["kind"] == "Voided"]
        assert len(voids) == 40 and all(g["reason"] == "tester residue" for g in voids)
        rows = drill(c, "FIN-4", "rate", "1")["rows"]
        assert sum(r["gst"] for r in rows) == t["gst"]
