# ruff: noqa: F403, F405
from _b2 import *


def test_write_methods_refused_and_system_label():
    c = client(OWNER)
    rid = c.get("/history", params={"limit": 1}).json()["items"][0]["id"]
    for m in ("PUT", "PATCH", "DELETE"):
        for path in ("/history", f"/history/{rid}"):
            r = c.request(m, path, json={})
            assert r.status_code in (403, 404, 405), (m, path, r.status_code)
    assert c.get(f"/history/{rid}").status_code == 200
    s = c.get("/history", params={"people": "system", "limit": 20}).json()["items"]
    assert s, "no system rows"
    bad = [i["person"]["name"] for i in s if not re.match(r"^System — \S", i["person"]["name"])]
    assert not bad, f"system rows not labelled 'System — <job>': {sorted(set(bad))}"
