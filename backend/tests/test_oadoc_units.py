"""OADOC REQ-1420: every owner-app figure key in contract.json states its unit (the lab tool proves the key list)."""

import json
from pathlib import Path

from services.owner_app_reports import LIVE
from tools import owner_app_units as U

CONTRACT = Path(__file__).resolve().parents[2] / "docs/owner-app/contract.json"


def test_every_live_report_has_its_keys_and_every_key_a_known_unit():
    t = U.table()
    assert set(LIVE) <= set(t)
    for code in LIVE:
        assert len(t[code]) >= 20, code
        assert set(t[code].values()) <= set(U.UNITS), code
        assert not [p for p in t[code] if any(s.startswith("_") or s == "drill" for s in p.split("."))]


def test_contract_units_are_the_table():
    c = json.loads(CONTRACT.read_text())
    got = {r["code"]: r["units"] for r in c["reports"] if r["live"]}
    assert got == {k: v for k, v in U.table().items() if k in LIVE}
    assert set(c["conventions"]["units"]) - {"_note"} == set(U.UNITS)


def test_the_rules_that_the_names_get_wrong_are_exceptions():
    u = U.table()
    assert u["INV-1"]["totals.landowner"] == "count" and u["INV-1"]["towers[].pct.*"] == "percent"
    assert u["SAL-1"]["totals.booked"] == "money_paise" and u["SAL-1"]["totals.signed"] == "count"
    assert u["CASH-DAY"]["closing_cash"] == "money_rupees" and u["CASH-DAY"]["closing_cash_paise"] == "money_paise"
    assert u["FIN-1"]["totals.due"] == "money_paise" and u["PRJ-1"]["totals.sold_pct"] == "percent"
    assert u["HISTORY"]["items[].changes_total"] == "count" and u["UNI-BOOK"]["ms"] == "milliseconds"


def test_every_tie_says_the_unit_of_its_sides():
    c = json.loads(CONTRACT.read_text())
    for r in c["reports"]:
        if r["live"] and any(p.startswith("ties[]") for p in r["units"]):
            assert r["tie_units"] == U.TIES[r["code"]] and set(r["tie_units"].values()) <= set(U.UNITS), r["code"]
    assert U.TIES["INV-1"]["Available = classic Inventory status"] == "count"
    assert (
        U.TIES["PRJ-1"]["Sold units = INV-1 Booked + Sold"] == "count"
        and U.TIES["PRJ-1"]["₹ sold = FIN-1"] == "money_paise"
    )
