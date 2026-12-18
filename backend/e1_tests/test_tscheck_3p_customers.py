"""JRN-334..337: customer create/edit, validation, duplicate phone; GOPAL duplicate removed."""
import uuid
from _h3p import client, ok


def test_customer_create_edit_validation():
    c = client()
    ph = "9" + str(uuid.uuid4().int)[:9]
    body = {"full_name": f"tscheck-3p Full {ph[-4:]}", "phone": ph, "email": f"tscheck{ph}@example.com",
            "preferred_channel": "whatsapp", "preferred_language": "hi",
            "address_current": {"line1": "1 Road", "city": "Patna", "state": "Bihar", "pincode": "800001"}}
    cu = ok(c.post("/customers", json=body))
    assert cu["customer_code"].startswith("CUST-") if "customer_code" in cu else True
    g = ok(c.get(f"/customers/{cu['id']}"))
    assert g["preferred_channel"] == "whatsapp" and g["preferred_language"] == "hi"
    dup = c.post("/customers", json={**body, "full_name": "tscheck-3p dup", "email": None})
    assert dup.status_code in (409, 422) and "Phone already on CUST-" in dup.text, dup.text
    pin = c.post("/customers", json={**body, "phone": "9" + str(uuid.uuid4().int)[:9], "address_current": {"city": "x", "pincode": "84600"}})
    assert pin.status_code == 422
    em = c.post("/customers", json={**body, "phone": "9" + str(uuid.uuid4().int)[:9], "email": "bad@mail"})
    assert em.status_code == 422
    up = ok(c.patch(f"/customers/{cu['id']}", json={"preferred_language": "en",
                                                   "address_current": {**body["address_current"], "city": "Gaya"}}))
    g = ok(c.get(f"/customers/{cu['id']}"))
    assert g["preferred_language"] == "en" and g["address_current"]["city"] == "Gaya", up


def test_gopal_duplicate_removed():
    c = client()
    items = ok(c.get("/customers", params={"search": "GOPAL", "page_size": 50}))["items"]
    codes = [i.get("customer_code") or i.get("code") for i in items]
    assert "CUST-2627-7941" in codes and "CUST-2627-7942" not in codes, codes
    p = ok(c.get("/customers", params={"search": "PUSHKAR", "page_size": 50}))["items"]
    assert "CUST-2627-7943" in [i.get("customer_code") or i.get("code") for i in p]
