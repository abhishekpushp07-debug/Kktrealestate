"""AT2 (phaseAPLC REQ-1733): `/owner-app/v1/me` adds `rights`, the person's website permissions (the same `web_user`
source every app route uses), sorted; nothing else in /me changes. The live journey (JRN-1101): tools/lab/at2_lab.py."""

import asyncio

import permissions as P
from routers import owner_app as OA

P5 = "reports.cash_vs_account.view"
CO = {"name": "KKT", "company_code": "KK0001"}


def _me(perms):
    user = {"id": "u1", "name": "N", "role_label": "R", "company": CO, "permissions": perms}
    return asyncio.run(OA.me(({"id": "L1"}, user)))


def test_rights_are_the_website_list_sorted_and_nothing_else_changes():
    owner = list(P.SYSTEM_ROLES["Super Admin"]["permissions"])
    sales = [p for p in P.SYSTEM_ROLES["Sales"]["permissions"] if p != P5]
    no_view = [p for p in owner if p != "finance.waiver.view"]
    for perms in (owner, sales, no_view):
        got = _me(list(reversed(perms)))
        assert set(got) == {"name", "role", "company", "rights", "user_id"} and got["user_id"] == "u1"  # + AT3
        assert (
            got["rights"] == sorted(perms) == sorted(OA.web_user({"permissions": perms, "company": CO})["permissions"])
        )
        assert got["company"] == {"name": "KKT", "code": "KK0001"} and (got["name"], got["role"]) == ("N", "R")
    assert "finance.waiver.view" in _me(owner)["rights"] and "finance.waiver.view" not in _me(no_view)["rights"]
    assert P5 not in _me(sales)["rights"]


def test_rights_follow_the_person_on_the_next_call():
    perms = ["finance.waiver.view", "sales.booking.view"]
    assert _me(perms)["rights"] == perms
    perms.remove("finance.waiver.view")  # the role changed: the next call's user (read fresh by device) has no right
    assert _me(perms)["rights"] == ["sales.booking.view"]
