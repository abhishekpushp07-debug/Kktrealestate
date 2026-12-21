"""FIN-5 Forecast: what should come in over the next 12 months? Billed-unpaid bills sit on their due dates
(FIN-3's open bills); not-yet-billed amounts (FIN-1 Not yet billed) are spread over each booking's pending plan stages by
their percent and placed on the stage plan's date. With no planned date they go to "Not yet scheduled" — no date is
invented (REQ-764)."""

import hashlib
import json
from collections import defaultdict
from datetime import date

from db import db
from reports_powerful import base as B
from reports_powerful.fin3 import _age, _inputs
from routers.reports_i import _expected_date
from services import allocation as AL
from services import clock

NOW, LATER, NOSCHED = "Past due", "Later", "Not yet scheduled — no planned date"
DEFS = [
    ("Billed, unpaid", "Bills already raised and not yet paid, on their due dates (= FIN-1 Balance due)."),
    (
        "Expected",
        "Not yet billed (= FIN-1 Not yet billed), spread over each booking's pending stages by their percent.",
    ),
    (NOSCHED, "Stage amounts whose plan has no date yet. Nothing is guessed."),
]


def _months(today: date) -> list[str]:
    y, m, out = today.year, today.month, []
    for _ in range(12):
        out.append(f"{y}-{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def _bucket(day: str | None, months: list[str], today: str) -> str:
    if not day:
        return NOSCHED
    if day < today:
        return NOW
    return day[:7] if day[:7] in months else LATER


async def build(user: dict, f: dict) -> dict:
    p5 = B.sees_p5(user)
    cid = user["company_id"]
    lk = await B.lookups(cid)
    today = clock.today()
    t, months = today.isoformat(), _months(today)
    rows = await B.bookings(user, f)
    blocks = {
        b["id"]: b async for b in db.blocks.find({"company_id": cid}, {"_id": 0, "id": 1, "construction_stages": 1})
    }
    sig = hashlib.sha1(json.dumps(blocks, sort_keys=True, default=str).encode()).hexdigest()  # stage plan dates
    key = (t, p5, sig, await B.masters_stamp(cid))
    per = await B.per_booking("fin5", rows, key, lambda miss: _compute(miss, blocks, today, months, p5))
    buckets = defaultdict(lambda: {"billed": 0, "expected": 0})
    by_project = defaultdict(lambda: {"billed": 0, "expected": 0, "unscheduled": 0})
    stages = defaultdict(lambda: {"expected": 0, "n": 0, "basis": None})  # (stage, planned day) — one date per row
    items, billed_all, exp_all = [], 0, 0
    for r in sorted(rows, key=lambda r: (r["booking_number"] or "", B.uid(r))):  # ORD3: detail rows in one fixed order
        x = per[r["id"]]
        pname = lk["projects"].get(r["project_id"], {}).get("name", "—")
        for it in x["items"]:
            k, amt = it["bucket"], it["amount"]
            items.append(it)
            if it["kind"] == "Billed":
                buckets[k]["billed"] += amt
                continue
            buckets[k]["expected"] += amt
            by_project[pname]["expected"] += amt
            by_project[pname]["unscheduled"] += amt if k == NOSCHED else 0
            st = stages[(it["stage"], it["date"] if k != NOSCHED else None)]
            st["expected"] += amt
            st["n"] += 1
            st["basis"] = it["basis"]
        billed_all += x["gross"]
        by_project[pname]["billed"] += x["gross"]
        exp_all += x["nb"]
    order = [NOW, *months, LATER, NOSCHED]
    month_rows = [{"bucket": k, **buckets[k], "total": buckets[k]["billed"] + buckets[k]["expected"]} for k in order]
    due = sum(B.money_of(r, p5)["due"] for r in rows)
    nbill = sum(B.money_of(r, p5)["notbilled"] for r in rows)
    ties = [
        {"check": "Billed, unpaid = FIN-1 Balance due", "a": billed_all, "b": due},
        {"check": "Expected = FIN-1 Not yet billed", "a": exp_all, "b": nbill},
        {"check": "Σ buckets = Billed + Expected", "a": sum(x["total"] for x in month_rows), "b": billed_all + exp_all},
    ]
    for x in ties:
        x["ok"] = x["a"] == x["b"]
    nxt3 = sum(x["total"] for x in month_rows[1:4])
    totals = {
        "billed": billed_all,
        "expected": exp_all,
        "now": buckets[NOW]["billed"] + buckets[NOW]["expected"],
        "next3": nxt3,
        "next12": sum(x["total"] for x in month_rows[1:13]),
        "unscheduled": buckets[NOSCHED]["expected"],
    }
    return {
        "code": "FIN-5",
        "name": "Forecast",
        "question": "What should come in over the next 12 months?",
        "account_only": not p5,
        "as_of": t,
        "totals": totals,
        "months": month_rows,
        "projects": [{"project": k, **v} for k, v in sorted(by_project.items())],
        "stages": sorted(
            ({"stage": k[0], "date": k[1], **v} for k, v in stages.items()),
            key=lambda x: (x["date"] or "9999", x["stage"]),
        ),
        "ties": ties,
        "ties_ok": all(x["ok"] for x in ties),
        "insights": insights(totals),
        "definitions": [{"term": a, "text": b} for a, b in DEFS],
        "items": items,
    }


async def _compute(miss: list[dict], blocks: dict, today, months: list[str], p5: bool) -> dict:
    """One booking's FIN-5 entries: its open bills on their due dates and its unbilled stages on the plan's dates."""
    t, ids = today.isoformat(), [r["id"] for r in miss]
    dem, ex = await _inputs(ids)
    plans = {
        b["id"]: b
        async for b in db.bookings.find(
            {"id": {"$in": ids}}, {"_id": 0, "id": 1, "payment_plan_snapshot": 1, "booking_date": 1}
        )
    }
    out = {}
    for r in miss:
        m = B.money_of(r, p5)
        oc = (ex.get(r["id"]) or {}).get("other_charges") or []
        ds = sorted(dem.get(r["id"], []), key=AL.history_key)  # ORD4: the ledger's own order, as FIN-3
        _, bills, _ = _age(r, r.get("summary") or {}, ds, oc, today, None, p5)
        gross = sum(x["open"] for x in bills)
        its = []
        for x in bills:
            k = _bucket(x["due_date"] or None, months, t) if x["due_date"] else NOW
            its.append(_item(r, "Billed", x["open"], k, x["bill"], x["due_date"]))
        nb, plan = m["notbilled"], plans.get(r["id"]) or {}
        raised = {d.get("installment_seq") for d in ds}
        pend = [
            i for i in (plan.get("payment_plan_snapshot") or {}).get("installments") or [] if i["seq"] not in raised
        ]
        pct, given = sum(i["percent"] for i in pend), 0
        for n, i in enumerate(pend if pct else []):
            amt = nb - given if n == len(pend) - 1 else round(nb * i["percent"] / pct)
            given += amt
            day, basis = _expected_date(i, {"booking_date": plan.get("booking_date")}, blocks.get(r["block_id"]), today)
            it = _item(r, "Expected", amt, _bucket(day, months, t), i.get("name") or "Stage", day)
            its.append(it | {"stage": i.get("name") or f"Stage {i['seq']}", "basis": basis})
        if not pct and nb:
            it = _item(r, "Expected", nb, NOSCHED, "No pending plan stage", None)
            its.append(it | {"stage": "No pending plan stage", "basis": None})
        out[r["id"]] = {"items": its, "gross": gross, "nb": nb}
    return out


def _item(r: dict, kind: str, amt: int, bucket: str, what: str, day: str | None) -> dict:
    flat = (r.get("flat_snapshot") or {}).get("flat_number") or ""
    return {
        "booking_id": r["id"],
        "kind": kind,
        "amount": amt,
        "bucket": bucket,
        "date": day,
        "k_bucket": bucket,
        "k_kind": kind,
        "_sort": amt,
        "_d": {
            "title": f"{r.get('customer_name') or '—'} · {flat}",
            "sub": f"{kind} · {what} · {day or 'no planned date'}",
            "link": f"/bookings/{r['id']}",
            "figs": [["Amount", amt, "pos" if kind == "Expected" else "neg"]],
        },
    }


def insights(t: dict) -> list[str]:
    from reports_powerful.fin1 import _cr

    out = [
        f"{_cr(t['next12'])} should come in over the next 12 months; {_cr(t['next3'])} in the next 3.",
        f"{_cr(t['now'])} is already past its due date.",
    ]
    if t["unscheduled"]:
        out.append(f"{_cr(t['unscheduled'])} has no planned stage date yet — it is not placed in any month.")
    return out
