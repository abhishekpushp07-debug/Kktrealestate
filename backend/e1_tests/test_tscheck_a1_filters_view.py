import uuid
from conftest import login
from _a1 import run
def test_multi_filters_consistent_and_view_roundtrip():
    c = login("admin@kkt.in"); full = run(c, "FIN-1")
    sgh = [t for t in full["towers"] if t["code"] == "SGH"][:2]
    f = {"projects": list({t["project_id"] for t in full["towers"]})[:2], "towers": [t["tower_id"] for t in sgh],
         "flat_types": ["2BHK", "3BHK"], "customer_type": ["Regular"]}
    d = run(c, "FIN-1", **f)
    assert {t["tower_id"] for t in d["towers"]} <= set(f["towers"])
    for k in ("billed", "due", "received"):
        assert sum(x[k] for x in d["towers"]) == d["totals"][k], k
    assert d["totals"]["billed"] <= full["totals"]["billed"]
    name = f"tscheck view {uuid.uuid4().hex[:6]}"
    r = c.post("/powerful/views", json={"report": "FIN-1", "name": name, "filters": f, "tab": "towers"})
    assert r.status_code in (200, 201), r.text[:300]
    vs = c.get("/powerful/views", params={"report": "FIN-1"}).json()
    vs = vs.get("items", vs) if isinstance(vs, dict) else vs
    v = [x for x in vs if x["name"] == name]; assert v, vs
    assert v[0]["tab"] == "towers"
    for k, val in f.items(): assert sorted(v[0]["filters"][k]) == sorted(val), k
