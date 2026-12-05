"""OA0 (REQ-1076, JRN-592/593): the owner-app docs are built from the code's report registry and cannot drift."""

import json

from tools import owner_app_docs as D


def test_docs_match_the_registry():
    md, cj = D.build()
    assert (D.DOCS / "REPORTS.md").read_text() == md, "REPORTS.md drifted: python -m tools.owner_app_docs --write"
    assert (D.DOCS / "contract.json").read_text() == cj, "contract.json drifted: python -m tools.owner_app_docs --write"


def test_every_report_has_ten_points_and_a_masked_sample():
    reg = D.registry()
    md = (D.DOCS / "REPORTS.md").read_text()
    c = json.loads((D.DOCS / "contract.json").read_text())
    assert {r["id"] for r in reg} >= {i for _, i in D.FIRST}
    for r in reg:
        sec = md.split(f"### {r['id']} · ")[1].split("\n### ")[0]
        assert all(f"**{p}:**" in sec for p in D.POINTS), r["id"]
    assert [x["code"] for x in c["reports"]] == [r["id"] for r in reg]
    assert all(x["sample"]["data"] and "matches_website" in x["sample"] for x in c["reports"])
    assert set(c["endpoints"]) >= {
        "catalog",
        "report",
        "health",
        "link",
        "unlink",
        "unlock",
        "lock_state",
    }
    text = json.dumps(c, ensure_ascii=False)
    assert "@kkt.in" not in text and "Person 1" in text  # names / e-mails masked


def test_renaming_a_report_in_the_registry_breaks_the_docs(monkeypatch):
    from routers import powerful as PW

    md, _ = D.build()
    monkeypatch.setitem(PW.REPORTS[0], "name", PW.REPORTS[0]["name"] + " (renamed)")
    assert D.build()[0] != md


def test_only_live_routes_are_live():
    """OA1 (REQ-1152) / OA2 (REQ-1170): the live /owner-app/v1 routes are exactly the contract's live endpoints, and the
    contract's live reports are exactly the reports the app serves."""
    from server import app

    c = json.loads((D.DOCS / "contract.json").read_text())
    want = {(e["method"], e["path"]) for e in c["endpoints"].values() if e.get("live")}
    live = {(m, r.path) for r in app.routes if "/owner-app/v1" in getattr(r, "path", "") for m in r.methods}
    assert live == want
    assert not [e for e in c["endpoints"].values() if not e.get("live") and (e["method"], e["path"]) in live]
    assert {r.path for r in app.routes if "/owner-app/" in getattr(r, "path", "")} - {p for _, p in live} == {
        "/api/owner-app/admin/links", "/api/owner-app/admin/links/{lid}", "/api/owner-app/admin/links/{lid}/approve",
        "/api/owner-app/admin/links/{lid}/reject", "/api/owner-app/admin/links/{lid}/revoke",
        "/api/owner-app/admin/report-health"}  # fmt: skip
    from services.owner_app_reports import LIVE

    assert c["live_reports"] == [i.lower() for i in LIVE]
    assert {r["code"] for r in c["reports"] if r["live"]} == set(LIVE)
