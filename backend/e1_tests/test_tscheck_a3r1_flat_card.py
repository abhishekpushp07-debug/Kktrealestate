import httpx

B = "http://localhost:8001/api"
FLATS = {"B-101": "8e018ce8-bff4-4645-aab5-d73c28718948", "B-104": "f4f9c23c-20a9-429a-818b-3c16f0fba7c0",
         "B-202": "30123d8b-2bf9-40a0-af63-c00c82ff7849"}


def _tok(email):
    r = httpx.post(f"{B}/auth/login", json={"email": email, "password": "Kkt@12345"})
    return {"Authorization": "Bearer " + r.json()["access_token"]}


def test_flat_card_held_and_booked():
    h = _tok("admin@kkt.in")
    for n in ("B-101", "B-202"):
        r = httpx.get(f"{B}/inventory/flat-card/{FLATS[n]}", headers=h)
        assert r.status_code == 200
        j = r.json()
        assert j["status"] == "Hold" and j["detail"]["by"] and j["price_paise"]
        assert {"since", "expires", "reason"} <= set(j["detail"])
    b = httpx.get(f"{B}/inventory/flat-card/{FLATS['B-104']}", headers=h).json()
    assert b["status"] == "Booked" and b["booking"]["id"]


def test_flat_card_404_and_unauth():
    h = _tok("admin@kkt.in")
    assert httpx.get(f"{B}/inventory/flat-card/nope-tscheck", headers=h).status_code == 404
    assert httpx.get(f"{B}/inventory/flat-card/{FLATS['B-101']}").status_code in (401, 403)
