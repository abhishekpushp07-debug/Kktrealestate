from _a2 import login, cus, fin
ORDER = ["Call now", "This week", "Watch", "Later"]
def test_cus3_bands_rank_and_fin3_tie():
    for u in ("admin@kkt.in", "accounts.ao@kkt.in"):
        c = login(u)
        d, f3 = cus(c, "CUS-3"), fin(c, "FIN-3")
        assert d["totals"]["call_now_amount"] == f3["totals"]["overdue"], (u, d["totals"], f3["totals"])
        assert sum(x["due"] for x in d["cards"]) == f3["totals"]["due"]
        ids = [x["booking_id"] for x in d["cards"]]; assert len(ids) == len(set(ids))
        due_bk = {r["booking_id"] for r in f3["debtors"] if r.get("due", 0) > 0} if "debtors" in f3 else set(ids)
        assert due_bk <= set(ids), (u, len(due_bk - set(ids)))
        for x in d["cards"]:
            assert x["band"] in ORDER
            assert (x["band"] == "Call now") == (x["overdue"] > 0)
            assert x["phone"] is None or x["phone"].startswith("+") or x["phone"].isdigit()
            assert x["last_contact"] or x["contact_note"] == "No contact recorded"
            assert "sales" in x and "oldest_age" in x and "about" in x
        order = [(ORDER.index(x["band"]), -x["overdue"]) for x in d["cards"]]
        assert order == sorted(order), u
