"""HA: /history/{id}/around always includes the clicked entry; shape {items, from, to}. TS7101 Owner, read-only."""
import httpx
B = "http://localhost:8001/api"

def test_around_includes_clicked():
    t = httpx.post(B + "/auth/staff/login", json={"code": "TS7101", "phone": "9876571001", "pin": "582913"}).json()["access_token"]
    h = {"Authorization": "Bearer " + t}
    r = httpx.get(B + "/history", headers=h, params={"limit": 50}, timeout=60); assert r.status_code == 200, r.text[:200]
    items = r.json().get("items") or []
    assert len(items) >= 3, r.text[:200]
    picks = [items[0], items[len(items) // 2], items[-1]]
    for it in picks:
        a = httpx.get(f"{B}/history/{it['id']}/around", headers=h, timeout=60)
        assert a.status_code == 200, a.text[:200]
        j = a.json()
        assert {"items", "from", "to"} <= set(j), list(j)
        extra = set(j) - {"items", "from", "to"}
        assert not extra or len(j["items"]) >= 300 or all(not j[k] for k in extra), (extra, len(j["items"]))
        assert any(x.get("id") == it["id"] for x in j["items"]), (it["id"], len(j["items"]))
        print(it["id"], len(j["items"]), sorted(j))
