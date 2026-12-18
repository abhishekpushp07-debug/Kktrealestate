"""JRN-173 + money correctness: Rs 10,000 cash receipt on Ramesh Jha C-404, then reversal.
Creates ONE tscheck- payment on that seeded booking and reverses it (net zero)."""
import time, pytest
from _h3i import st, find_booking, surfaces, post_cash, reverse

AMT = 10000
P = AMT * 100
_s = {}


def _coll_total(api, booking_id):
    r = api.get("/reports/v3/collections")
    rows = [x for x in r.json()["rows"] if x.get("booking_id") == booking_id]
    return sum(x["total_paise"] for x in rows), st(r), r.json()["totals"]


def _bvc(api):
    r = api.get("/reports/v3/bills-vs-collection")
    return r.json()["totals"], st(r)


@pytest.fixture(scope="module")
def run(api):
    b = find_booking(api, "Ramesh Jha", "C-404")
    before = surfaces(api, b)
    cb, _, ctot_b = _coll_total(api, b["id"])
    bvc_b, _ = _bvc(api)
    p = post_cash(api, b["id"], AMT, "3i-jrn173")
    _s.update(b=b, before=before, cb=cb, ctot_b=ctot_b, bvc_b=bvc_b, p=p)
    yield _s
    if not _s.get("reversed"):
        api.post(f"/payments/{p['id']}/reverse", json={"reason": "tscheck cleanup"})


def test_after_save_reports_move(api, run):
    b, bf = run["b"], run["before"]
    time.sleep(2)
    t0 = time.time()
    af = surfaces(api, b)
    o0, o1 = bf["outstanding"], af["outstanding"]
    assert o1["jama_paise"] - o0["jama_paise"] == P, (o0, o1)
    assert o0["outstanding_paise"] - o1["outstanding_paise"] == min(P, o0["outstanding_paise"]), (o0, o1)
    assert af["card"]["received_paise"] - bf["card"]["received_paise"] == P
    ca, tm, ctot = _coll_total(api, b["id"])
    assert ca - run["cb"] == P, (run["cb"], ca)
    cs0, cs1 = bf["customer_status"], af["customer_status"]
    cva0, cva1 = bf["cash_vs_account"], af["cash_vs_account"]
    _s["cs_delta"] = (cs1["cash_received"] + cs1["account_received"]) - (cs0["cash_received"] + cs0["account_received"])
    _s["cva_delta"] = cva1["cash_received_paise"] - cva0["cash_received_paise"]
    bvc1, _ = _bvc(api)
    _s["bvc_delta"] = bvc1.get("collected_paise", 0) - run["bvc_b"].get("collected_paise", 0)
    print("deltas CS/CVA/BVC", _s["cs_delta"], _s["cva_delta"], _s["bvc_delta"], "elapsed", time.time() - t0)
    assert _s["cs_delta"] == _s["cva_delta"] == _s["bvc_delta"], _s
    for k in ["collections", "outstanding", "customer-status", "bills-vs-collection", "cash-vs-account"]:
        r = api.get(f"/reports/v3/{k}")
        assert r.status_code == 200 and st(r) is not None and st(r) <= 300, (k, st(r))


def test_reversal_restores(api, run):
    reverse(api, run["p"]["id"]); _s["reversed"] = True
    time.sleep(2)
    af = surfaces(api, run["b"])
    bf = run["before"]
    for key, fields in [("outstanding", ["udhar_paise", "jama_paise", "outstanding_paise"]),
                        ("customer_status", ["bills_raised", "cash_received", "account_received", "cash_dues", "account_dues"]),
                        ("cash_vs_account", ["cash_received_paise", "account_received_paise", "cash_balance_paise"])]:
        for f in fields:
            assert af[key][f] == bf[key][f], (key, f, bf[key][f], af[key][f])
    assert af["card"]["balance"] == bf["card"]["balance"]
    assert af["c360"]["due_paise"] == bf["c360"]["due_paise"]
