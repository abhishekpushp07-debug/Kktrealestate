# ruff: noqa: F403, F405
from _b1b import *
U = "tscheck.b1b@kkt.in"
def test_fin2_open_rest_closed():
    c = ulogin(U)
    assert pw_run(c, "FIN-2") == 200 and pw_drill(c, "FIN-2") == 200 and pw_export(c, "FIN-2") == 200
    got = {k: pw_run(c, k) for k in ("FIN-1", "FIN-3", "FIN-4", "FIN-5", "PRJ-1", "PRJ-4")}
    assert set(got.values()) == {403}, got
    assert classic(c, "project-statement") == 403 and old_project_statement(c) == 403
    assert universal(c) == 403
    assert classic(c, "customer-statement") == 403
    assert classic(c, "customer-status") == 200 and classic_export(c, "customer-status") == 403
    assert c.get("/powerful/sections").json()["sections"] == ["fin"]
