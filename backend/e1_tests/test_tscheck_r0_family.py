from _h3j import admin, customer

def test_family_add_search_remove():
    c = admin()
    r = c.get("/family"); assert r.status_code == 200
    assert any(i["name"] == "Ajay Malhotra" for i in r.json()["items"]), r.text[:300]
    cu = customer(c, "fam")
    s = c.get("/family/search", params={"q": cu["phone"][-10:]}); assert s.status_code == 200, s.text
    assert cu["id"] in s.text, s.text[:300]
    r = c.post("/family", json={"customer_id": cu["id"], "note": "tscheck-r0"}); assert r.status_code in (200, 201), r.text
    row = [i for i in c.get("/family").json()["items"] if i["customer_id"] == cu["id"]]
    assert row and row[0]["added_by_name"] and row[0]["added_at"], row
    r = c.delete(f"/family/{cu['id']}"); assert r.status_code in (200, 204), r.text
    assert not [i for i in c.get("/family").json()["items"] if i["customer_id"] == cu["id"]]
    # customer record unchanged shape: no family field leaks
    cr = c.get(f"/customers/{cu['id']}").json()
    assert not any("family" in k.lower() for k in cr), list(cr)

def test_family_search_by_flat():
    c = admin()
    s = c.get("/family/search", params={"q": "C-1204"}); assert s.status_code == 200, s.text
    assert "Ajay Malhotra" in s.text, s.text[:300]

def test_family_forbidden_for_sales():
    from conftest import login
    r = login("sales@kkt.in").get("/family")
    assert r.status_code in (401, 403), (r.status_code, r.text[:200])
