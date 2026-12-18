"""APUI2 JRN-837/841: owner-app report figures (Company level + project filter). Link is revoked at the end."""
from ap1_helpers import c, link_and_approve, revoke, OA


def test_fin1_company_and_project_filter():
    h = c()
    lid, key, ah = link_and_approve(h)
    try:
        k = {"Authorization": "Bearer " + key}
        cat = h.get(OA + "/catalog", headers=k)
        assert cat.status_code == 200, cat.text[:200]
        cj = cat.json()
        assert len(cj["reports"]) == 10, [r["id"] for r in cj["reports"]]
        pid = cj["options"]["projects"][0]["id"]
        a = h.get(OA + "/reports/fin-1?level=company&size=1", headers=k)
        assert a.status_code == 200, a.text[:200]
        tot = a.json()["data"]["totals"]
        assert isinstance(tot["due"], int)
        b = h.get(OA + f"/reports/fin-1?level=company&size=1&projects={pid}", headers=k)
        assert b.status_code == 200, b.text[:200]
        bj = b.json()
        assert bj["filters_applied"], bj["filters_applied"]
        assert bj["data"]["totals"]["due"] <= tot["due"]
        # no key -> 401
        assert h.get(OA + "/reports/fin-1").status_code == 401
    finally:
        assert revoke(h, lid, ah).status_code == 200
