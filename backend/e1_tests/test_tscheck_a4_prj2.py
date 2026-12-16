import collections
from _a4 import login, ok, classic
def test_unbilled_and_dual_bars():
    c = login("admin@kkt.in"); j = ok(c, 2)
    for t in j["towers"]: assert "construction_pct" in t and "billed_pct" in t
    assert j["totals"]["unbilled_n"] == len(j["unbilled"])
    for u in j["unbilled"]: assert u.get("booking") and u.get("stage") and "expected" in str(u.keys())
def test_reconciling_item_named_in_definitions():
    c = login("admin@kkt.in"); j = ok(c, 2)
    gap = classic(c)["totals"]["demanded_paise"] - j["totals"]["billed"]
    txt = " ".join(d["text"] + d["term"] for d in j["definitions"]).lower()
    assert gap == 0 or "cancel" in txt, f"classic demanded - PRJ-2 billed = {gap} paise but definitions do not name cancelled-booking reconciling item: {txt[:300]}"
