from _r1 import run
def test_compare_and_scale(api):
    j = run(api, {"compare": "last_month", "scale": "l"}, ["exec"])
    assert j["compare"]["key"] == "last_month" and j["compare"]["as_of"] < j["as_of"]
    assert "compared with last month" in j["scope"] and "₹ L" in j["scope"]
    k = j["sections"]["exec"]["kpis"]
    assert any(any(x in str(v) for x in ("change","prev","compare")) for kp in k for v in kp.keys()), k[0]
    assert "last month" in j["sections"]["exec"]["insights"][0]
    e = run(api, {"scale": "exact"}, ["exec"]); assert "₹ L" not in e["scope"]
