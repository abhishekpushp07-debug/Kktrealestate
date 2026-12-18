# ruff: noqa: F403, F405
from _b1 import *
def test_tree_shape():
    t=tree(admin()); ids={n["id"] for n in walk(t["tree"])}
    for i in ["reports","reports.powerful","reports.universal","reports.classic","reports.control","reports.powerful.FIN-2","payments.received"]: assert i in ids
    sp={c for s in t["specials"] for c in s["codes"]}
    for c in ["reports.cash_vs_account.view","reports.cash_vs_account.export","sales.kyc.reveal","inventory.hold.release_any","inventory.real_status.view","finance.waiver.approve","finance.refund.approve","admin.role.edit"]: assert c in sp
    assert all(s.get("warning") for s in t["specials"])
    assert not (sp & codes_under({"id":"x","see":[],"change":[],"children":t["tree"]}))
