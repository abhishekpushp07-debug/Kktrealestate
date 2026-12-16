import json
from _a4 import login, prj, P5_WORDS
def test_ao_account_only_no_leak():
    a = login("accounts.ao@kkt.in")
    for n in range(1, 6):
        r = prj(a, n)
        if r.status_code == 403: continue
        j = r.json(); assert j["account_only"] is True
        s = json.dumps(j); assert '"p5"' not in s and not P5_WORDS.search(s), (n, P5_WORDS.search(s))
        if n == 4: assert "avg_rate" not in j["measures"]
        for fmt in ("pdf", "xlsx"):
            assert a.post(f"/powerful/prj/PRJ-{n}/export/{fmt}", json={"filters": {}}).status_code == 200
def test_ao_can_open_prj1_prj4():
    a = login("accounts.ao@kkt.in")
    assert [prj(a, n).status_code for n in (1, 4)] == [200, 200], "criterion expects accounts.ao to see Agreement value (Account) on PRJ-1 and Average rate hidden on PRJ-4"
def test_no_cvp_perm_gets_403():
    s = login("sales@kkt.in")
    for n in (2, 5):
        assert prj(s, n).status_code == 403
        assert s.post(f"/powerful/prj/PRJ-{n}/drill", json={"filters": {}, "by": "all"}).status_code == 403
        assert s.post(f"/powerful/prj/PRJ-{n}/export/pdf", json={"filters": {}}).status_code == 403
    assert "PRJ-2" not in json.dumps(s.get("/powerful/headlines").json())
def test_headlines_equal_reports():
    c = login("admin@kkt.in"); h = c.get("/powerful/headlines").json()["cards"]
    assert h["PRJ-1"]["value"] == prj(c, 1).json()["totals"]["sold_pct"]
    assert h["PRJ-2"]["value"] == prj(c, 2).json()["totals"]["unbilled"]
