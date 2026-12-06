"""Iteration 48: the due-audit tool's paise → ₹ formatting (its report was 10× off), and the PDF filter line."""

import importlib.util
import pathlib

from reports_powerful.export import filter_line

_SPEC = importlib.util.spec_from_file_location(
    "due_audit", pathlib.Path(__file__).resolve().parents[1] / "tools" / "lab" / "due_audit.py"
)
due_audit = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(due_audit)


def test_rupees_indian_grouping_from_paise():
    r = due_audit.rupees
    assert r(13670771400) == "₹13,67,07,714"
    assert r(13547432200) == "₹13,54,74,322"
    assert r(11292200) == "₹1,12,922"
    assert r(155010000) == "₹15,50,100"
    assert r(33273587600) == "₹33,27,35,876"
    assert r(2521125200) == "₹2,52,11,252"
    assert r(1396200) == "₹13,962"
    assert r(99900) == "₹999" and r(100) == "₹1" and r(0) == "₹0"
    assert r(12345) == "₹123.45" and r(-500000) == "−₹5,000"


def test_filter_line_in_plain_words():
    names = {"p1": "Shree Ganesh Heights", "b1": "Tower A", "b2": "Tower B", "CASH": "P5 mode", "UPI": "UPI"}
    f = {"projects": ["p1"], "towers": ["b1", "b2"], "flat_types": ["2BHK"], "modes": ["CASH", "UPI"],
         "from_date": "2026-04-01", "to_date": "2026-11-28"}  # fmt: skip
    assert filter_line(f, names, True) == (
        "Filters: Project = Shree Ganesh Heights · Tower = A, B · BHK = 2BHK · Mode = P5 mode, UPI · "
        "Period = 1 Apr 2026 – 28 Nov 2026"
    )
    ao = filter_line(f, names, False)
    assert "P5" not in ao and "Mode = UPI" in ao  # never a P5 chip or value for an Account-only viewer
    assert filter_line({}, names, True) == "Filters: none (all data)"
