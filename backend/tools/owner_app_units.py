"""OADOC (REQ-1420): the unit of every owner-app figure key, per report, for contract.json / REPORTS.md.

The keys come from owner_app_figure_keys.json: every leaf path of every live report's `data`, all levels and pages,
for a P5 and an Account-only person, written by tools/lab/oadoc_keys.py from a lab copy. Their units come from the
rules below (the key's own name and value type) and each report's exceptions. Paths use `[]` for list rows and `*` for
keys that are data (a status, band or category name). Keys under `_d` / `_sort` are display and sort helpers, not
figures. python -m tools.owner_app_units  (prints the table)"""

import json
import re
from pathlib import Path

KEYS_FILE = Path(__file__).with_name("owner_app_figure_keys.json")
UNITS = {
    "money_paise": "an amount in paise (₹1 = 100)",
    "money_rupees": "an amount in rupees (CASH-DAY's plain keys; each has a _paise twin)",
    "count": "a whole number of things (flats, bookings, people, pages)",
    "percent": "a percentage, 0–100",
    "days": "a number of days",
    "sqft": "an area in square feet (not in the first five: an area is not a count)",
    "seconds": "a duration in seconds",
    "milliseconds": "a duration in milliseconds",
    "text": "words, a date, an id or a yes/no",
    "money_paise|count": "a tie's two sides (a = this report's figure, b = the figure it must equal); both sides have "
    "the one unit that reports[].tie_units gives for that check — never guess",
}
_PCT = re.compile(r"(^|_)pct($|_)|percent")
_DAYS = re.compile(r"(^|_)days?($|_)|(^|_)age$")
_SQFT = re.compile(r"(^|_)area($|_)|sqft$")
_COUNT_END = re.compile(r"(^|_)(n|count|pages|units|flats|customers|bookings|stages|debtors|holders)$")
_COUNT = {"active", "done", "family", "floor", "floor_no", "remaining", "total", "hold", "available", "blocked",
          "booked", "sold", "not_for_sale", "landowner", "pending_cheques", "sold_family", "sold_regular"}  # fmt: skip
EXCEPT = {  # report → path → unit, where the name says one thing and the website figure is another
    "*": {"ties[].a": "money_paise|count", "ties[].b": "money_paise|count"},
    "FIN-2": {"totals.receipts": "count"},
    "HISTORY": {"items[].changes_total": "count"},
    "INV-1": {"towers[].*": "count", "towers[].pct.*": "percent"},
    "PRJ-1": {"totals.agreement_pending": "count"},
    "SAL-1": {"totals.booked": "money_paise", "totals.signed": "count", "totals.pending": "count",
              "totals.this_month": "count", "totals.cancelled": "count"},
    "UNI-BOOK": {"ms": "milliseconds", "estimate.seconds": "seconds", "sections.collections.months[].*": "money_paise",
                 "sections.dues.heat[].*": "money_paise", "sections.money.total": "money_paise",
                 "sections.inventory.rate_per_sqft": "money_paise"},
}  # fmt: skip


_M, _C, _T = "money_paise", "count", "text"
TIES = {  # report → tie `check` → the unit of both its sides (a = this report's figure, b = the other one)
    "FIN-1": {"Bills raised = Σ ledger bills": _M, "Received + Waived = Σ ledger payments": _M,
              "Received = flat value + other charges": _M, "Billed = Received + Waived + Due − Advance": _M,
              "Net position = classic project-statement Balance": _M, "Σ towers = total (Bills raised)": _M},
    "FIN-2": {"Σ day-book days = Collected": _M, "Σ banks + P5 mode = Collected": _M, "Σ banks = Collected": _M,
              "Σ modes = Collected": _M,
              "Cheques in hand / bounced are not in Collected": _M},
    "FIN-3": {"Σ bands = Σ open bills": _M, "Σ bands = Balance due (FIN-1, per share)": _M,
              "Σ customers = Total due": _M},
    "CUS-1": {"Total due = FIN-1 Balance due": _M, "Advance held = FIN-1 Advance held": _M,
              "Net position = FIN-1 Net position": _M, "Regular + Family = all customers": _M},
    "INV-1": {"Σ status counts = classic Inventory status": _C, "Available = classic Inventory status": _C,
              "Hold = classic Inventory status": _C, "Booked = classic Inventory status": _C,
              "Sold = classic Inventory status": _C, "Blocked = classic Inventory status": _C,
              "Not for sale = classic Inventory status": _C},
    "PRJ-1": {"₹ sold = FIN-1": _M, "Due = FIN-1 balance due": _M, "Σ tower ₹ sold = FIN-1": _M,
              "Sold units = INV-1 Booked + Sold": _C},
    "SAL-1": {"₹ booked = Σ register (live)": _M, "Bookings = live register rows": _C, "Σ monthly bars = bookings": _C},
    "UNI-BOOK": {"Σ towers = all (balance due)": _M, "Σ towers = all (received)": _M,
                 "Regular + Family = All (balance due)": _M, "Regular + Family = All (deal value)": _M,
                 "No negative balance due": _T, "Received P5 mode = Σ cleared P5 receipts": _M},
}  # fmt: skip


def rule(code: str, path: str, types: list[str]) -> str:
    """The unit from the key's own name and value type (no exception)."""
    k = path.split(".")[-1].removesuffix("[]")
    if not {"int", "float"} & set(types):
        return "text"
    if _PCT.search(k):
        return "percent"
    if _SQFT.search(k):
        return "sqft"
    if _DAYS.search(k):
        return "days"
    if k in _COUNT or _COUNT_END.search(k):
        return "count"
    if code == "CASH-DAY" and not k.endswith("_paise"):
        return "money_rupees"
    return "money_paise"


def unit(code: str, path: str, types: list[str]) -> str:
    return EXCEPT.get(code, {}).get(path) or EXCEPT["*"].get(path) or rule(code, path, types)


def keys() -> dict:
    return json.loads(KEYS_FILE.read_text())


def table() -> dict:
    """report → {figure path: unit} for every key in owner_app_figure_keys.json."""
    return {code: {p: unit(code, p, t) for p, t in ks.items()} for code, ks in keys().items()}


if __name__ == "__main__":
    for code, ks in table().items():
        print(code, json.dumps(ks, ensure_ascii=False))
