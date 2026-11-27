from conftest import login
from _a1 import run
SBI = "State Bank of India **********7890"
def test_fin2_this_month_and_daybook():
    d = run(login("admin@kkt.in"), "FIN-2")
    import os
    mine = 100000 if os.path.exists("/app/backend/e1_tests/tscheck_a1_receipt.json") else 0  # our one tscheck UPI receipt
    assert d["totals"]["collected"] - mine == 2510090300, d["totals"]
    assert sum(x["amount"] for x in d["days"]) == d["totals"]["collected"]
    assert d["ties_ok"], d["ties"]
def test_fin2_cheques_sbi():
    c = login("admin@kkt.in"); full = run(c, "FIN-2")
    d = run(c, "FIN-2", from_date="2026-02-01", to_date=full["as_of"], banks=[SBI])
    ih = {x["receipt"]: x["amount"] for x in d["in_hand"]}; bo = {x["receipt"]: x["amount"] for x in d["bounced"]}
    assert ih.get("KKT/2627/51364") == 4000000, ih
    assert bo.get("KKT/2526/29585") == 10390000 and bo.get("KKT/2526/29587") == 29390000, bo
    assert sum(x["amount"] for x in d["days"]) == d["totals"]["collected"]
    rc = {x.get("receipt") for x in d["receipts"]} if isinstance(d["receipts"], list) else set()
    assert not ({"KKT/2526/29585", "KKT/2526/29587", "KKT/2627/51364"} & rc), "uncleared cheque counted in Collected"
