"""CUS-2 Payment Behaviour Scorecard: who pays on time and who doesn't? "On time" is the classic payment-behaviour
definition (definitions.bill_settle_days, as in the classic behaviour report): a bill is on time when it is fully
settled by its due date, oldest first, receipts and approved waivers counted. Score A–E from the on-time %."""

import asyncio
from datetime import date

from db import db
from reports_powerful import base as B
from reports_powerful import fin3
from services import clock
from services import definitions as D

NO_PROMISE = "Promise dates are not recorded yet"
TOP = 10  # top & bottom 10
SCORES = ["A", "B", "C", "D", "E", "Nothing due yet"]
CLASSIC = {"A": "Prompt", "B": "Mostly on time", "C": "Mostly on time", "D": "Often late", "E": "Often late"}
DEFS = [
    ("On time", ("A bill fully settled by its due date (oldest bill first; receipts and approved waivers count) — "
                 "the classic payment-behaviour rule. A bill still open after its due date is late up to today.")),
    ("Score", ("A ≥ 90 % on time · B 75–89 % · C 60–74 % · D 40–59 % · E < 40 %; Nothing due yet when no bill is "
               "due. A = Prompt, B/C = Mostly on time, D/E = Often late in the classic report.")),
    ("Average days late", "The average days past the due date over the bills that were late."),
    ("Bounced cheques", "Receipts marked Bounced up to the as-of day."),
    ("Account-only view", "You see the Account share only: every figure is computed on Account bill lines and Account receipts."),
    ("Reminders sent", "Payment reminders sent from the reminder screen."),
    ("Broken promises", "Promise dates are not recorded yet: a promise is only a free-text note on the booking."),
    ("Trend", "Each month's on-time % as it stood at that month's end, from data dated up to that day only."),
]  # fmt: skip


def score(pct: int | None) -> str:
    if pct is None:
        return "Nothing due yet"
    return "A" if pct >= 90 else "B" if pct >= 75 else "C" if pct >= 60 else "D" if pct >= 40 else "E"


def _pct(on: int, n: int) -> int | None:
    return round(100 * on / n) if n else None


async def _counts(coll, match: dict) -> dict:
    pipe = [{"$match": match}, {"$group": {"_id": "$booking_id", "n": {"$sum": 1}}}]
    return {x["_id"]: x["n"] async for x in coll.aggregate(pipe)}


async def settle_days(ids: list[str], as_of: date, p5: bool) -> dict:
    """Full access: the classic rule as is (both shares). Account-only (A1 REQ-756): the same rule on the Account
    share alone — Account bill lines against Account paid-to-date (receipts + waivers, oldest first)."""
    if p5:
        return await D.bill_settle_days(ids, as_of)
    cut, bills, paid = as_of.isoformat(), {}, {}
    q = {"booking_id": {"$in": ids}, "voided": {"$ne": True}, "status": {"$ne": "Cancelled"}}
    async for d in db.demands.find(
        q, {"_id": 0, "booking_id": 1, "due_date": 1, "demand_date": 1, "account_demand_paise": 1}
    ):
        if (d.get("demand_date") or "") <= cut and d.get("due_date") and d.get("account_demand_paise"):
            bills.setdefault(d["booking_id"], []).append((d["due_date"][:10], d["account_demand_paise"]))
    proj = {"_id": 0, "booking_id": 1, "date": 1, "account_paid_cum_paise": 1}
    cur = db.ledger_entries.find({"booking_id": {"$in": list(bills)}, "date": {"$lte": cut}}, proj)
    async for e in cur.sort([("booking_id", 1), ("seq", 1)]).batch_size(5000):
        paid.setdefault(e["booking_id"], []).append((e["date"], e.get("account_paid_cum_paise") or 0))
    out = {}
    for bid, bl in bills.items():
        rows, cum, i, late = paid.get(bid, []), 0, 0, []
        for due, amt in sorted(bl):
            cum += amt
            while i < len(rows) and rows[i][1] < cum:
                i += 1
            if i < len(rows):
                late.append((date.fromisoformat(rows[i][0][:10]) - date.fromisoformat(due)).days)
            elif due < cut:
                late.append((as_of - date.fromisoformat(due)).days)
        out[bid] = late
    return out


async def _bounces(ids: list[str], day: date, p5: bool) -> dict:
    out: dict = {}
    q = {"booking_id": {"$in": ids}, "status": "Bounced", "bounced_at": {"$lte": clock.day_end_utc(day)}}
    proj = {"_id": 0, "booking_id": 1, "payment_mode_code": 1, "amount_paise": 1, "allocations": 1, "against": 1,
            "payment_category": 1}  # fmt: skip
    async for p in db.payments.find(q, proj):
        parts = D.receipt_parts(p)
        if p5 or parts["Account"]:  # Account-only: Account receipts only
            out[p["booking_id"]] = out.get(p["booking_id"], 0) + 1
    return out


def _month_ends(day: date, n: int = 6) -> list[date]:
    return fin3._month_ends(day, n)


async def build(user: dict, f: dict) -> dict:
    p5, cid = B.sees_p5(user), user["company_id"]
    day = date.fromisoformat(f["as_of"]) if f.get("as_of") else clock.today()
    lk = await B.lookups(cid)
    rows = await B.bookings(user, f)
    await B.apply_as_of(rows, f)
    ids = [r["id"] for r in rows]
    q = {"company_id": cid, "booking_id": {"$in": ids}}
    ends = _month_ends(day)
    settle, bounces, waivers, reminders, last, *trend = await asyncio.gather(
        settle_days(ids, day, p5),
        _bounces(ids, day, p5),
        _counts(db.waivers, q | {"status": "Approved"} | ({} if p5 else {"target.share": {"$ne": "Cash"}})),
        _counts(db.reminders, q | {"deleted_at": None, "as_of": {"$lte": day.isoformat()}}),
        fin3._last_paid(ids, day.isoformat(), p5),
        *[settle_days(ids, e, p5) for e in ends],
    )
    per: dict = {}
    for r in sorted(rows, key=lambda r: (r["booking_number"] or "", B.uid(r))):  # ORD3: one order whatever the read
        c = per.setdefault(r.get("customer_id"), {
            "customer_id": r.get("customer_id"), "customer": r.get("customer_name"), "customer_type": r["customer_type"],
            "sales": lk["users"].get(r.get("sales_user_id"), "—"), "flats": [], "booking_ids": [],
            "bills_due": 0, "on_time": 0, "late": 0, "late_days": 0, "bounces": 0, "waivers": 0, "reminders": 0,
            "last_payment": None,
        })  # fmt: skip
        c["flats"].append((r.get("flat_snapshot") or {}).get("flat_number"))
        c["booking_ids"].append(r["id"])
        for late in settle.get(r["id"], []):
            c["bills_due"] += 1
            if late <= 0:
                c["on_time"] += 1
            else:
                c["late"] += 1
                c["late_days"] += late
        c["bounces"] += bounces.get(r["id"], 0)
        c["waivers"] += waivers.get(r["id"], 0)
        c["reminders"] += reminders.get(r["id"], 0)
        if (lp := last.get(r["id"])) and lp > (c["last_payment"] or ""):
            c["last_payment"] = lp
    custs = []
    for c in per.values():
        pct = _pct(c["on_time"], c["bills_due"])
        s = score(pct)
        custs.append(c | {"flats": ", ".join(x for x in c["flats"] if x), "on_time_pct": pct, "score": s,
                          "classic": CLASSIC.get(s, "Nothing due yet"), "k_score": s,
                          "avg_days_late": round(c["late_days"] / c["late"]) if c["late"] else 0})  # fmt: skip
    custs.sort(key=lambda c: (c["customer_type"] != "Regular", SCORES.index(c["score"]), -(c["on_time_pct"] or 0),
                              c["customer"] or "", c["customer_id"] or ""))  # fmt: skip
    n = sum(c["bills_due"] for c in custs)
    on = sum(c["on_time"] for c in custs)
    late_n, late_d = sum(c["late"] for c in custs), sum(c["late_days"] for c in custs)
    bands = [{"score": s, "classic": CLASSIC.get(s, "Nothing due yet"), "n": sum(1 for c in custs if c["score"] == s)}
             for s in SCORES]  # fmt: skip
    totals = {f"score_{b['score'][0] if b['score'] != SCORES[-1] else 'none'}": b["n"] for b in bands}
    totals |= {"customers": len(custs), "bills_due": n, "on_time": on, "on_time_pct": _pct(on, n),
               "avg_days_late": round(late_d / late_n) if late_n else 0,
               "bounced": sum(c["bounces"] for c in custs), "broken_promises": NO_PROMISE}  # fmt: skip
    tr = []
    for e, st in zip(ends, trend, strict=True):
        ls = [x for i in ids for x in st.get(i, [])]
        tr.append({"m": e.isoformat()[:7], "day": e.isoformat(), "bills": len(ls),
                   "on_time_pct": _pct(sum(1 for x in ls if x <= 0), len(ls))})  # fmt: skip
    graded = [c for c in custs if c["on_time_pct"] is not None]
    best = sorted(graded, key=lambda c: (-c["on_time_pct"], c["avg_days_late"], c["customer"] or ""))[:TOP]
    worst = sorted(graded, key=lambda c: (c["on_time_pct"], -c["avg_days_late"], c["customer"] or ""))[:TOP]
    ties = [
        {"check": "Σ score bands = customers", "a": sum(b["n"] for b in bands), "b": len(custs)},
        {"check": "on time + late = bills due", "a": on + late_n, "b": n},
    ]
    for t in ties:
        t["ok"] = t["a"] == t["b"]
    return {
        "code": "CUS-2",
        "name": "Payment Behaviour Scorecard",
        "question": "Who pays on time and who doesn't?",
        "account_only": not p5,
        "as_of": day.isoformat(),
        "totals": totals,
        "bands": bands,
        "best": best,
        "worst": worst,
        "customers": custs,
        "trend": tr,
        "ties": ties,
        "ties_ok": all(t["ok"] for t in ties),
        "insights": insights(totals, custs, best, worst, p5),
        "definitions": [{"term": a, "text": b} for a, b in DEFS if not p5 or a != "Account-only view"],
        "items": [_item(c) for c in custs],
    }


def _item(c: dict) -> dict:
    """The drill row (REQ-751): k_cube = the cubes this customer counts in; _d = how the drill shows it."""
    cube = [k for k, ok in (("ontime", c["bills_due"]), ("late", c["late"]), ("bounced", c["bounces"])) if ok]
    figs = [["Bills due", c["bills_due"], "", "n"], ["On time", c["on_time"], "pos", "n"],
            ["Paid late", c["late"], "neg", "n"], ["Bounces", c["bounces"], "", "n"]]  # fmt: skip
    return {**c, "booking_id": c["booking_ids"][0], "_sort": -(c["on_time_pct"] or 0), "k_cube": cube,
            "_d": {"title": c["customer"] or "—", "sub": f"Score {c['score']} · {c['flats']}",
                   "link": f"/customers/{c['customer_id']}", "figs": figs}}  # fmt: skip


def insights(t: dict, custs: list, best: list, worst: list, p5: bool) -> list[str]:
    if not t["bills_due"]:
        return ["No bill has fallen due yet for these filters."]
    out = [
        f"{t['on_time']} of {t['bills_due']} bills were settled by their due date: {t['on_time_pct']}% on time.",
        f"Late bills ran {t['avg_days_late']} days late on average; {t['bounced']} cheque(s) bounced.",
        f"{t['score_A']} customer(s) score A (Prompt); {t['score_D'] + t['score_E']} score D or E (Often late).",
    ]
    if worst:
        out.append(f"Lowest on-time: {worst[0]['customer']} at {worst[0]['on_time_pct']}%.")
    out.append(NO_PROMISE + " — broken promises cannot be counted.")
    if not p5:
        out.append("You see the Account share only.")
    return out
