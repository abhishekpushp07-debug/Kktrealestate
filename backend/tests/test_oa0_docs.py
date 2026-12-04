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


def test_no_owner_app_route_is_live_yet():
    from server import app

    assert not [r.path for r in app.routes if "/owner-app" in getattr(r, "path", "")]  # REQ-1078: a spec until OA2
