# ruff: noqa: F403, F405
from _b2 import *


def test_accounts_forbidden_old_audit_ok():
    c = client(ACC)
    assert c.get("/history").status_code == 403
    assert c.get("/history/options").status_code == 403
    assert c.get("/audit-logs", params={"limit": 5}).status_code == 200


def test_view2_no_export_view_can():
    c2 = client(VIEW2)
    assert c2.get("/history", params={"limit": 1}).status_code == 200
    assert c2.post("/history/exports", json={"format": "xlsx", "filters": {}}).status_code == 403
    assert wait_export(client(VIEW), "xlsx")[:2] == b"PK"
