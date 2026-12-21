"""FIN-3 Dues & Ageing: who owes what, and for how long? Each booking's unpaid bills by the same oldest-paid-first
rule as every ageing figure (definitions.open_lines); bands by days past the due date; a line without a due date sits in
"Other bills". Total due ties to FIN-1 Balance due."""

import heapq
from collections import defaultdict
from datetime import date, timedelta

from db import db
from reports_powerful import base as B
from services import allocation as AL
from services import clock
from services import definitions as D

BANDS = ("Not due", "0-30", "31-60", "61-90", "90+", "Other bills")
DEFS = [
    ("Total due", "The same Balance due as FIN-1: bills raised − received − waived, where the customer still owes."),
    (
        "Bands",
        "Days past the bill's due date. Oldest bills are taken as paid first; the unpaid rest sits on newer bills.",
    ),
    ("Other bills", "Unpaid amounts on a bill with no due date."),
    ("Advance on another share", "Money paid ahead on one share of the same booking; it lowers that booking's due."),
]
DEM = {"_id": 0, "id": 1, "booking_id": 1, "demand_number": 1, "milestone_name": 1, "installment_name": 1}
DEM |= {"due_date": 1, "demand_date": 1, "posted_at": 1, "status": 1, "voided": 1}
DEM |= {"cash_demand_paise": 1, "account_demand_paise": 1}


def _age(r: dict, s: dict, dem: list[dict], oc: list[dict], day: date, billed_by: date | None, p5: bool):
    """(bands, open bills, visible advance) of one booking from its share state `s`."""
    out, live = D.outstanding(s), D._live_demands(dem, billed_by)
    shares = [
        ("Account", [(d.get("due_date"), d.get("account_demand_paise", 0), d) for d in live], out["account_paise"]),
        ("Other charges", [(due, amt, None) for due, amt in D.oc_parts(oc, billed_by)], out["other_charges_paise"]),
    ]
    keys = ["account_due_paise", "other_charges_due_paise"]
    if p5:
        shares.insert(
            0, ("P5", [(d.get("due_date"), d.get("cash_demand_paise", 0), d) for d in live], out["cash_paise"])
        )
        keys.append("cash_due_paise")
    bands, bills = dict.fromkeys(BANDS, 0), []
    for share, lines, unpaid in shares:
        got, left = D.open_lines(lines, unpaid)
        for (due, _, d), take in got:
            if take > 0:
                band = "Other bills" if not due else D.band_of(due, day)
                bands[band] += take
                name = (d or {}).get("milestone_name") or (d or {}).get("installment_name") or "Other charge"
                bills.append(
                    _bill(r, (d or {}).get("demand_number") or "Other charge", name, due, take, share, band, day)
                )
        if left > 0:
            bands["Other bills"] += left
            bills.append(_bill(r, "No bill line", "Unpaid with no bill line", None, left, share, "Other bills", day))
    adv = sum(max(-(s.get(k) or 0), 0) for k in keys)
    return bands, bills, adv


def _bill(r: dict, number: str, name: str, due: str | None, amt: int, share: str, band: str, day: date) -> dict:
    age = (day - date.fromisoformat(due)).days if due else None
    return {
        "booking_id": r["id"],
        "customer": r.get("customer_name"),
        "flat": (r.get("flat_snapshot") or {}).get("flat_number"),
        "bill": number,
        "name": name,
        "due_date": due,
        "age": age,
        "open": amt,
        "share": share,
        "band": band,
        "k_band": band,
        "k_booking": r["id"],
        "_sort": amt,
        "_d": {
            "title": f"{r.get('customer_name') or '—'} · {(r.get('flat_snapshot') or {}).get('flat_number') or ''}",
            "sub": f"{number} · {name} · due {due or '—'}{f' · {age} days' if age and age > 0 else ''} · {share}",
            "link": f"/bookings/{r['id']}",
            "figs": [["Open", amt, "neg"]],
        },
    }


async def _inputs(ids: list[str]) -> tuple[dict, dict]:
    dem = defaultdict(list)
    async for d in db.demands.find({"booking_id": {"$in": ids}, "voided": {"$ne": True}}, DEM):
        dem[d["booking_id"]].append(d)
    ex = {
        b["id"]: b
        async for b in db.bookings.find(
            {"id": {"$in": ids}}, {"_id": 0, "id": 1, "other_charges": 1, "agreement.status": 1}
        )
    }
    return dem, ex


async def _last_paid(ids: list[str], day: str, p5: bool) -> dict:
    out: dict = {}
    proj = {"_id": 0, "booking_id": 1, "payment_date": 1, "payment_mode_code": 1, "cleared_at": 1, "amount_paise": 1}
    proj |= {"allocations": 1, "against": 1, "payment_category": 1}
    async for p in db.payments.find({"booking_id": {"$in": ids}, "status": D.CLEARED}, proj):
        got = D.received_on(p)
        parts = D.receipt_parts(p)
        if got and got <= day and (p5 or parts["Account"] + parts["Other"]):
            out[p["booking_id"]] = max(out.get(p["booking_id"], ""), got)
    return out


def _month_ends(day: date, n: int) -> list[date]:
    out = [day]
    for _ in range(n - 1):
        out.append(out[-1].replace(day=1) - timedelta(days=1))
    return out[::-1]


async def build(user: dict, f: dict) -> dict:
    p5 = B.sees_p5(user)
    lk = await B.lookups(user["company_id"])
    today = clock.today()
    day = date.fromisoformat(f["as_of"]) if f.get("as_of") else today
    past = day < today
    rows = await B.bookings(user, f)
    ids = [r["id"] for r in rows]
    await B.apply_as_of(rows, f)
    custs = {
        c["id"]: c
        async for c in db.customers.find(
            {"id": {"$in": list({r.get("customer_id") for r in rows})}}, {"_id": 0, "id": 1, "phone": 1}
        )
    }
    key = (day.isoformat(), today.isoformat(), p5, await B.masters_stamp(user["company_id"]))
    per = await B.per_booking("fin3", rows, key, lambda miss: _compute(miss, day, past, p5))
    bands, bills, debtors = dict.fromkeys(BANDS, 0), [], []
    gross_all = adv_all = 0
    for r in sorted(rows, key=lambda r: (r["booking_number"] or "", B.uid(r))):  # ORD3: output order only
        x = per[r["id"]]
        b, bl = x["b"], x["bl"]
        m = B.money_of(r, p5)
        due, gross = m["due"], sum(b.values())
        gross_all, adv_all = gross_all + gross, adv_all + m["advance"]
        for k in BANDS:
            bands[k] += b[k]
        bills += bl
        if not due and not gross:
            continue
        late = [x for x in bl if x["age"] and x["age"] > 0]
        oldest = min(late or bl, key=lambda x: x["due_date"] or "9999", default=None)
        nxt = min((x["due_date"] for x in bl if x["due_date"] and x["due_date"] >= day.isoformat()), default=None)
        blk = lk["blocks"].get(r["block_id"], {})
        debtors.append(
            {
                "booking_id": r["id"],
                "booking": r["booking_number"],
                "customer_id": r.get("customer_id"),
                "customer": r.get("customer_name"),
                "phone": (custs.get(r.get("customer_id")) or {}).get("phone"),
                "flat": (r.get("flat_snapshot") or {}).get("flat_number"),
                "project": lk["projects"].get(r["project_id"], {}).get("name", "—"),
                "tower": blk.get("name", "—"),
                "tower_id": r["block_id"],
                "due": due,
                "overdue": sum(v for k, v in b.items() if k not in ("Not due", "Other bills")),
                "d90": b["90+"],
                "oldest_bill": oldest["bill"] if oldest else None,
                "oldest_due": oldest["due_date"] if oldest else None,
                "oldest_age": oldest["age"] if oldest else None,
                "last_payment": x["last"],
                "next_due": nxt,
                "agreement": x["agreement"],
            }
        )
    debtors.sort(key=lambda x: -x["due"])
    tot_due = sum(x["due"] for x in debtors)
    customers = defaultdict(lambda: {"due": 0, "overdue": 0, "d90": 0, "bookings": 0})
    for x in debtors:
        c = customers[x["customer_id"]]
        c.update(customer=x["customer"], phone=x["phone"], customer_id=x["customer_id"])
        for k in ("due", "overdue", "d90"):
            c[k] += x[k]
        c["bookings"] += 1
    trend = [
        {"m": me.isoformat()[:7], "day": me.isoformat(), "due": sum(per[i]["trend"][n][0] for i in ids),
         "overdue": sum(per[i]["trend"][n][1] for i in ids)}
        for n, me in enumerate(_month_ends(day, 6))
    ] if ids else []  # fmt: skip
    overdue = sum(v for k, v in bands.items() if k not in ("Not due", "Other bills"))
    totals = {
        "due": tot_due,
        "gross": gross_all,
        "advance": adv_all,
        "net": tot_due - adv_all,
        "overdue": overdue,
        "d90": bands["90+"],
        "other_bills": bands["Other bills"],
        "not_due": bands["Not due"],
        "debtors": sum(1 for x in debtors if x["due"]),
        "d90_n": sum(1 for x in debtors if x["d90"]),
    }
    ties = [
        {"check": "Σ bands = Σ open bills", "a": sum(bands.values()), "b": sum(x["open"] for x in bills)},
        {"check": "Σ bands = Balance due (FIN-1, per share)", "a": gross_all, "b": tot_due},
        {"check": "Σ customers = Total due", "a": sum(c["due"] for c in customers.values()), "b": tot_due},
    ]
    for x in ties:
        x["ok"] = x["a"] == x["b"]
    return {
        "code": "FIN-3",
        "name": "Dues & Ageing",
        "question": "Who owes what, and for how long?",
        "account_only": not p5,
        "as_of": day.isoformat(),
        "totals": totals,
        "bands": [
            {"band": k, "amount": v, "n": len({x["booking_id"] for x in bills if x["band"] == k})}
            for k, v in bands.items()
        ],
        "top": heapq.nlargest(10, debtors, key=lambda x: x["due"]),
        "debtors": debtors,
        "customers": sorted(customers.values(), key=lambda c: -c["due"]),
        "trend": trend,
        "ties": ties,
        "ties_ok": all(x["ok"] for x in ties),
        "insights": insights(totals, debtors, p5),
        "definitions": [{"term": a, "text": b} for a, b in DEFS],
        "items": bills,
    }


async def _compute(miss: list[dict], day: date, past: bool, p5: bool) -> dict:
    """One booking's FIN-3 row: ageing bands, open bills, advance, last payment, agreement and its 6 month-end dues
    (the share state of each month's last day). Only bookings whose marker moved come here (A1-e)."""
    ids = [r["id"] for r in miss]
    shares = await D.shares_as_of(ids, day) if past else {}
    dem, ex = await _inputs(ids)
    last = await _last_paid(ids, day.isoformat(), p5)
    ends = _month_ends(day, 6)
    many = await D.shares_as_of_many(ids, ends)
    out = {}
    for r in miss:
        s = shares.get(r["id"], {}) if past else (r.get("summary") or {})
        oc = (ex.get(r["id"]) or {}).get("other_charges") or []
        ds = sorted(dem.get(r["id"], []), key=AL.history_key)  # ORD2: the ledger's own order (history_key)
        b, bl, adv = _age(r, s, ds, oc, day, day if past else None, p5)
        trend = []
        for me in ends:
            if (r.get("booking_date") or "") > me.isoformat():
                trend.append((0, 0))
                continue
            mb, _, _ = _age(r, many[me].get(r["id"], {}), ds, oc, me, me, p5)
            trend.append((sum(mb.values()), sum(v for k, v in mb.items() if k not in ("Not due", "Other bills"))))
        agr = ((ex.get(r["id"]) or {}).get("agreement") or {}).get("status") or "Not signed"
        out[r["id"]] = {"b": b, "bl": bl, "adv": adv, "last": last.get(r["id"]), "agreement": agr, "trend": trend}
    return out


def insights(t: dict, debtors: list[dict], p5: bool) -> list[str]:
    from reports_powerful.fin1 import _cr, _pct

    if not debtors:
        return ["Nobody owes money on these filters."]
    out = [
        f"{t['debtors']} bookings owe {_cr(t['due'])}; {_cr(t['overdue'])} ({_pct(t['overdue'], t['gross'] or 1, 0)}) is past its due date.",
        f"{t['d90_n']} bookings have {_cr(t['d90'])} unpaid for more than 90 days.",
        f"The biggest debtor is {debtors[0]['customer']} ({debtors[0]['flat']}) with {_cr(debtors[0]['due'])}.",
    ]
    if t["other_bills"]:
        out.append(f"{_cr(t['other_bills'])} sits on bills with no due date.")
    if not p5:
        out.append("You see the Account share only.")
    return out
