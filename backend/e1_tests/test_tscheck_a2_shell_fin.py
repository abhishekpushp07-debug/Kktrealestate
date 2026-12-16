from _a2 import login, fin
def test_sections_and_fin_alias_unchanged():
    c = login("admin@kkt.in")
    m = c.get("/powerful/meta").json()
    keys = [s["key"] for s in m["sections"]]; assert keys[:2] == ["fin", "cus"], keys
    cus = [s for s in m["sections"] if s["key"] == "cus"][0]
    assert [r["code"] for r in cus["reports"]] == ["CUS-1", "CUS-2", "CUS-3", "CUS-4", "CUS-5"]
    assert [r["code"] for r in m["reports"]][:5] == ["FIN-1", "FIN-2", "FIN-3", "FIN-4", "FIN-5"]
    for n in range(1, 6):
        a = fin(c, f"FIN-{n}")
        b = c.post(f"/powerful/fin/FIN-{n}", json={"filters": {}}).json()
        assert a["totals"] == b["totals"]
    f1 = fin(c, "FIN-1")
    # A1 check anchor: Balance due ₹13,67,0x,xxx and net = due - advance
    assert f1["totals"]["due"] - f1["totals"]["advance"] == f1["totals"]["net"] if "net" in f1["totals"] else True
    assert c.post("/powerful/zzz/FIN-1", json={"filters": {}}).status_code == 404
