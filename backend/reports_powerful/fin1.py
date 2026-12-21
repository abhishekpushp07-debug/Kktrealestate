"""FIN-1 Money Position: where is all our money right now? Sums of the ledger booking summary per booking (base.money_of),
grouped project → tower → booking; tie-out against the ledger lines of the same bookings."""

import asyncio
import heapq
from collections import defaultdict
from datetime import date

from db import db
from reports_powerful import base as B
from services import clock
from services import definitions as D

DEFS = [
    (
        "Total deal (incl. charges)",
        "Agreement value plus every other charge on the booking, penalties such as cheque-bounce charges included. "
        'So it can be above the Universal book\'s "Total deal value", which does not count those charges.',
    ),
    ("Bills raised", "Every demand, other-charge demand and agreement increase posted to the ledger."),
    ("Received", "Flat value received + other charges received = total received (cleared payments, less waivers)."),
    ("Waived", "Approved waivers; they settle a bill like money received."),
    ("Balance due", "What customers still owe, share by share (as Home ageing and the Outstanding report)."),
    ("Advance held", "Money received beyond the bills raised, share by share; it never settles another share's bill."),
    ("Net position", "Balance due − Advance held (= the classic project statement's Balance)."),
    ("Not yet billed", "Total deal (incl. charges) − bills raised: stages still to come."),
    ("P5 / Account", "The two shares; staff without P5 permission see the Account share only."),
    ("Home loan", "Disbursements by the customer's bank (part of the Account share)."),
    ("Refunds owed", "Refund payable on cancelled bookings − refunds already paid (as the classic Cancelled report)."),
    ("As of", "A past date shows every figure from the ledger lines dated on or before that day."),
]


def _months(n: int, end: date | None = None) -> list[str]:
    t = end or clock.today()
    y, m, out = t.year, t.month, []
    for _ in range(n):
        out.append(f"{y:04d}-{m:02d}")
        y, m = (y - 1, 12) if m == 1 else (y, m - 1)
    return out[::-1]


async def _ledger(rows: list[dict], day: str | None = None) -> tuple[dict, dict]:
    """Σ bills / payments of the same bookings' ledger lines dated up to the As-of day (tie-out) and the 12 months'
    movement ending that month. A1-e: summed from per-booking rows; only bookings whose ledger moved are re-read."""
    end = date.fromisoformat(day) if day else None
    ms = _months(12, end)

    async def compute(miss):
        per = {r["id"]: [0, 0, {}] for r in miss}
        q = {"booking_id": {"$in": list(per)}} | ({"date": {"$lte": day}} if day else {})
        proj = {"_id": 0, "booking_id": 1, "udhar_paise": 1, "jama_paise": 1, "date": 1}
        async for e in db.ledger_entries.find(q, proj):
            x, u, j = per[e["booking_id"]], e.get("udhar_paise") or 0, e.get("jama_paise") or 0
            x[0] += u
            x[1] += j
            m = (e.get("date") or "")[:7]
            if m in ms:
                b, p = x[2].get(m, (0, 0))
                x[2][m] = (b + u, p + j)
        return per

    per = await B.per_booking("fin1-ledger", rows, (day, ms[-1]), compute)
    tot, months = {"billed": 0, "paid": 0}, {m: {"billed": 0, "paid": 0} for m in ms}
    for u, j, mm in per.values():
        tot["billed"] += u
        tot["paid"] += j
        for m, (b, p) in mm.items():
            months[m]["billed"] += b
            months[m]["paid"] += p
    return tot, months


async def build(user: dict, f: dict) -> dict:
    p5 = B.sees_p5(user)
    lk, rows = await asyncio.gather(B.lookups(user["company_id"]), B.bookings(user, f))
    day = f["as_of"] if B.is_past(f) else None
    await B.apply_as_of(rows, f)
    loans = await B.home_loans([r["id"] for r in rows], day)
    towers, projects, items, tot = defaultdict(dict), defaultdict(dict), [], {}
    for r in rows:
        m = B.money_of(r, p5) | {"loan": loans.get(r["id"], 0), "n": 1}
        blk = lk["blocks"].get(r["block_id"], {})
        prj = lk["projects"].get(r["project_id"], {})
        items.append(
            {
                "booking_id": r["id"],
                "booking": r["booking_number"],
                "customer": r.get("customer_name"),
                "flat": (r.get("flat_snapshot") or {}).get("flat_number"),
                "tower_id": r["block_id"],
                "tower": blk.get("name", "—"),
                "project_id": r["project_id"],
                "project": prj.get("name", "—"),
                **m,
            }
        )
        t = towers[r["block_id"]]
        t.update(
            {
                "tower_id": r["block_id"],
                "tower": blk.get("name", "—"),
                "project_id": r["project_id"],
                "project": prj.get("name", "—"),
                "code": prj.get("code", ""),
            }
        )
        B.add(t, m)
        p = projects[r["project_id"]]
        p.update({"project_id": r["project_id"], "project": prj.get("name", "—"), "code": prj.get("code", "")})
        B.add(p, m)
        B.add(tot, m)
    for k in B.MONEY_KEYS:
        tot.setdefault(k, 0)
    led, months = await _ledger(rows, day)
    tot["refunds_owed"] = (ro := await B.refunds_owed(user, f, p5))["paise"]
    tot["refunds_n"], tot["refunds_unsplit"] = ro["bookings"], ro["unsplit"]
    full = tot
    if not p5:  # the ledger lines hold both shares: tie the full figures server-side, show only the result
        full = {}
        for r in rows:
            B.add(full, B.money_of(r, True))
        months = None
    top_due = heapq.nlargest(10, items, key=lambda r: r["due"])  # before ORD3's sort: the top-10 cut stays as 12.2.7
    items.sort(key=lambda r: (r["booking"] or "", B.uid(r)))  # ORD3: detail rows / xlsx Data in one fixed order
    tw = sorted(
        towers.values(), key=lambda t: (t["code"], lk["blocks"].get(t["tower_id"], {}).get("position") or 0, t["tower"])
    )
    ties = [
        {"check": "Bills raised = Σ ledger bills", "a": full.get("billed", 0), "b": led["billed"], "ledger": True},
        {
            "check": "Received + Waived = Σ ledger payments",
            "a": full.get("received", 0) + full.get("waived", 0),
            "b": led["paid"],
            "ledger": True,
        },
        {
            "check": "Received = flat value + other charges",
            "a": tot["received"],
            "b": tot["flat_received"] + tot["other_received"],
        },
        {
            "check": "Billed = Received + Waived + Due − Advance",
            "a": tot["billed"],
            "b": tot["received"] + tot["waived"] + tot["due"] - tot["advance"],
        },
        {
            "check": "Net position = classic project-statement Balance",
            "a": full.get("net", 0),
            "b": -D.two_sided(full.get("billed", 0), full.get("received", 0), full.get("waived", 0))[
                "balance_signed_paise"
            ],  # the statement's own two-sided balance of the same bookings
            "ledger": True,
        },
        {"check": "Σ towers = total (Bills raised)", "a": sum(t["billed"] for t in tw), "b": tot["billed"]},
    ]
    for x in ties:
        x["ok"] = x["a"] == x["b"]
        if x.pop("ledger", False) and not p5:
            x["a"] = x["b"] = None
    return {
        "code": "FIN-1",
        "name": "Money Position",
        "question": "Where is all our money right now?",
        "account_only": not p5,
        "as_of": f.get("as_of") or clock.today().isoformat(),
        "totals": tot,
        "towers": tw,
        "projects": sorted(projects.values(), key=lambda p: p["code"]),
        "top_due": top_due,
        "months": [{"m": k, **v} for k, v in months.items()] if months else None,
        "ties": ties,
        "ties_ok": all(x["ok"] for x in ties),
        "insights": insights(tot, tw, p5),
        "definitions": [{"term": a, "text": b} for a, b in DEFS if p5 or "P5" not in a + b],
        "items": items + ro["rows"],
    }


def _pct(a, b, d=1):
    return f"{(a * 100 / b):.{d}f} %" if b else "0 %"


def _cr(p):
    return f"₹{p / 1e9:,.2f} Cr" if abs(p) >= 1e9 else f"₹{p / 1e7:,.2f} L" if abs(p) >= 1e7 else f"₹{p / 100:,.0f}"


def insights(t: dict, towers: list[dict], p5: bool) -> list[str]:
    if not t["n"]:
        return ["No bookings match these filters."]
    big = max(towers, key=lambda x: x["due"])
    out = [
        f"We have collected {_pct(t['received'], t['billed'])} of everything billed ({_cr(t['received'])} of {_cr(t['billed'])}).",
        f"{big['project']} · {big['tower']} holds {_pct(big['due'], t['due'] or 1, 0)} of all dues — {_cr(big['due'])} across {big['n']} bookings.",
        f"{_cr(t['notbilled'])} ({_pct(t['notbilled'], t['deal'], 0)} of the total deal) is not billed yet; it becomes bills as stages complete.",
        f"Flat value received {_cr(t['flat_received'])} + other charges {_cr(t['other_received'])} = {_cr(t['received'])}.",
    ]
    if p5:
        out.append(
            f"P5 is {_pct(t['p5'], t['received'], 0)} of money received; Account is {_pct(t['account'], t['received'], 0)}."
        )
    else:
        out.append("You see the Account share only.")
    return out
