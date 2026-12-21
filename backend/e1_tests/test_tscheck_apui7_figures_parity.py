"""APUI7 JRN-1233: owner-app FIN-1 totals equal the website's FIN-1 totals (UI pocket changes no data).
Creates its own lab link via the helper and revokes it at the end."""
from ap1_helpers import c, link_and_approve, revoke, OA
from conftest import login


def test_fin1_totals_equal_website():
    h = c()
    lid, key, ah = link_and_approve(h)
    try:
        k = {"Authorization": "Bearer " + key}
        a = h.get(OA + "/reports/fin-1?level=company&size=1", headers=k)
        assert a.status_code == 200, a.text[:200]
        app = a.json()["data"]["totals"]
        web = login("admin@kkt.in").post("/powerful/fin/FIN-1", json={"filters": {}})
        assert web.status_code == 200, web.text[:200]
        wt = web.json()["totals"]
        for key_ in ("due", "deal", "billed", "received", "advance", "net"):
            assert app[key_] == wt[key_], (key_, app[key_], wt[key_])
        assert h.get(OA + "/reports/fin-1").status_code == 401
    finally:
        assert revoke(h, lid, ah).status_code == 200
