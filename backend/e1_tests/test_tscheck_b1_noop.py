# ruff: noqa: F403, F405
from _b1 import *
def test_every_role_noop():
    c=admin()
    for r in c.get("/roles",params={"limit":100}).json()["items"]:
        before=c.get(f"/roles/{r['id']}").json()
        n0=c.get("/audit-logs",params={"entity_id":r["id"],"limit":5}).json()
        x=c.put(f"/roles/{r['id']}/sections", json={"permissions":before["permissions"],"version":before["version"]})
        assert x.status_code==200 and x.json()["changed"] is False, (r["name"], x.text)
        after=c.get(f"/roles/{r['id']}").json()
        assert after["permissions"]==before["permissions"] and after.get("updated_at")==before.get("updated_at"), r["name"]
        s=c.post(f"/roles/{r['id']}/sections/summary", json={"permissions":before["permissions"],"version":before["version"]}).json()
        assert s["changed"] is False
