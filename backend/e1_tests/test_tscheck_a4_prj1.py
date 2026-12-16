from _a4 import login, ok
P = "8e4ef80c-0ce8-4fe6-8c46-7b552afe0d8a"
def test_cubes_and_fin1_tie_all_and_project():
    c = login("admin@kkt.in")
    for f in ({}, {"projects": [P]}):
        t = ok(c, 1, **f)["totals"]
        for k in ("sold_pct", "value_sold", "collected_pct", "due", "construction_pct", "next_stage", "agreement_pending"): assert k in t
        fin = c.post("/powerful/fin/FIN-1", json={"filters": f}).json()["totals"]
        assert (t["value_sold"], t["received"], t["due"]) == (fin["deal"], fin["received"], fin["due"]), (f, t, fin)
def test_five_facts_drill_to_n():
    c = login("admin@kkt.in"); facts = ok(c, 1)["facts"]; assert len(facts) == 5
    for f in facts:
        r = c.post("/powerful/prj/PRJ-1/drill", json={"filters": {}, "by": "cube", "id": f["id"]})
        assert r.status_code == 200 and len(r.json()["rows"]) == f["n"], (f, r.text[:200])
