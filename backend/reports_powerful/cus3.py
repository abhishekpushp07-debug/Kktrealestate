"""CUS-3 Today's Collection Call List: whom do we call today, and about what? Every figure is FIN-3's (the same open
bills, oldest-paid-first, the same P5 visibility), so Call-now overdue = FIN-3 Overdue. Bands: Call now = anything past
due; This week = nothing overdue, something due within 7 days; Watch = next due in 8–30 days; Later = the rest."""

from datetime import date, timedelta

from db import db
from reports_powerful import base as B
from reports_powerful import fin3
from reports_powerful.cus2 import NO_PROMISE

BANDS = ["Call now", "This week", "Watch", "Later"]
CUBE = {"Call now": "now", "This week": "week", "Watch": "watch", "Later": "later"}  # the screen's cube ids
NO_CONTACT = "No contact recorded"
DEFS = [
    ("Call now", "Any amount past its due date (= FIN-3 Overdue for the same filters)."),
    ("This week", "Nothing overdue, but a bill falls due within the next 7 days."),
    ("Watch", "The next bill falls due in 8–30 days."),
    ("Later", "Money is due but no bill falls due within 30 days (or the bill has no due date). Shown under All."),
    ("Promise note", "The free-text promise-to-pay note on the booking. Promise dates are not recorded yet."),
    ("Last contact", "The latest follow-up on the customer's converted lead; none recorded reads 'No contact recorded'."),
]  # fmt: skip


async def _contacts(cids: list[str]) -> dict:
    out: dict = {}
    proj = {"_id": 0, "converted_customer_id": 1, "follow_ups": 1, "next_follow_up_at": 1}
    async for ld in db.leads.find({"converted_customer_id": {"$in": cids}, "deleted_at": None}, proj):
        fu = sorted(ld.get("follow_ups") or [], key=lambda x: x.get("at") or "")
        c = out.setdefault(ld["converted_customer_id"], {"last": None, "note": None, "next": None})
        if fu and (fu[-1].get("at") or "") > (c["last"] or ""):
            c["last"], c["note"] = fu[-1].get("at"), fu[-1].get("note")
        nx = ld.get("next_follow_up_at")
        if nx and (not c["next"] or nx < c["next"]):
            c["next"] = nx
    return out


async def build(user: dict, f: dict) -> dict:
    r3 = await fin3.build(user, f)
    p5, day = not r3["account_only"], date.fromisoformat(r3["as_of"])
    rows = {r["id"]: r for r in await B.bookings(user, f)}
    lk = await B.lookups(user["company_id"])
    bills: dict = {}
    for b in r3["items"]:
        bills.setdefault(b["booking_id"], []).append(b)
    promises = {b["id"]: (b.get("promise_to_pay") or {}) async for b in db.bookings.find(
        {"id": {"$in": list(rows)}, "promise_to_pay.note": {"$nin": [None, ""]}}, {"_id": 0, "id": 1, "promise_to_pay": 1})}  # fmt: skip
    contact = await _contacts(list({d["customer_id"] for d in r3["debtors"]}))
    w7, w30 = (day + timedelta(days=7)).isoformat(), (day + timedelta(days=30)).isoformat()
    cards = []
    for d in r3["debtors"]:
        if not d["due"]:
            continue
        bl = bills.get(d["booking_id"], [])
        late = sorted((x for x in bl if x["age"] and x["age"] > 0), key=lambda x: -x["age"])
        nxt = d["next_due"]
        band = (
            "Call now"
            if d["overdue"]
            else "This week"
            if nxt and nxt <= w7
            else "Watch"
            if nxt and nxt <= w30
            else "Later"
        )
        about = late[0] if late else min((x for x in bl if x["due_date"]), key=lambda x: x["due_date"], default=None)
        r, c = rows.get(d["booking_id"], {}), contact.get(d["customer_id"]) or {}
        pr = promises.get(d["booking_id"])
        due_soon = (sum(x["open"] for x in bl if x["due_date"] and day.isoformat() <= x["due_date"] <= w7)
                    if band == "This week" else 0)  # fmt: skip
        cards.append({
            "booking_id": d["booking_id"], "booking": d["booking"], "customer_id": d["customer_id"],
            "customer": d["customer"], "customer_type": r.get("customer_type"), "flat": d["flat"], "tower": d["tower"],
            "project": d["project"], "phone": d["phone"], "band": band, "k_band": band,
            "overdue": d["overdue"], "due": d["due"],
            "oldest_age": late[0]["age"] if late else None,
            "about": f"{about['name']} ({about['bill']})" if about else "Unpaid balance",
            "due_soon": due_soon,
            "next_due": nxt,
            "promise_note": pr.get("note") if pr else None,
            "last_contact": c.get("last"), "contact_note": c.get("note") or (None if c.get("last") else NO_CONTACT),
            "next_follow_up": c.get("next"),
            "sales": lk["users"].get(r.get("sales_user_id"), "—"),
            "_sort": d["overdue"],
            "k_cube": [CUBE[band], *(["promises"] if pr and pr.get("note") else [])],
            "_d": {"title": f"{d['customer'] or '—'} · {d['flat'] or ''}", "sub": band, "link": f"/bookings/{d['booking_id']}",
                   "figs": [["Overdue", d["overdue"], "neg"], ["Due", d["due"], ""],
                            *([["Due in 7 days", due_soon, ""]] if band == "This week" else [])]},
        })  # fmt: skip
    cards.sort(key=lambda x: (BANDS.index(x["band"]), -x["overdue"], -(x["oldest_age"] or 0), x["customer"] or ""))
    by = {b: [x for x in cards if x["band"] == b] for b in BANDS}
    call_od = sum(x["overdue"] for x in by["Call now"])
    totals = {
        "call_now": len(by["Call now"]), "call_now_amount": call_od, "this_week": len(by["This week"]),
        "this_week_amount": sum(x["due_soon"] for x in by["This week"]), "watch": len(by["Watch"]),
        "later": len(by["Later"]), "promises": sum(1 for x in cards if x["promise_note"]),
        "missed_promises": NO_PROMISE, "due": sum(x["due"] for x in cards),
    }  # fmt: skip
    ties = [
        {"check": "Call-now overdue = FIN-3 Overdue", "a": call_od, "b": r3["totals"]["overdue"]},
        {"check": "Σ cards due = FIN-3 Total due", "a": totals["due"], "b": r3["totals"]["due"]},
        {"check": "every booking with a due sits in one band", "a": sum(len(v) for v in by.values()), "b": len(cards)},
    ]
    for t in ties:
        t["ok"] = t["a"] == t["b"]
    plist = [x for x in cards if x["promise_note"]]
    return {
        "code": "CUS-3",
        "name": "Today's Collection Call List",
        "question": "Whom do we call today, and about what?",
        "account_only": not p5,
        "as_of": day.isoformat(),
        "totals": totals,
        "bands": [
            {
                "band": b,
                "n": len(by[b]),
                "overdue": sum(x["overdue"] for x in by[b]),
                "due": sum(x["due"] for x in by[b]),
            }
            for b in BANDS
        ],
        "cards": cards,
        "promises": plist,
        "ties": ties,
        "ties_ok": all(t["ok"] for t in ties),
        "insights": insights(totals, by, p5),
        "definitions": [{"term": a, "text": b} for a, b in DEFS],
        "items": cards,
    }


def insights(t: dict, by: dict, p5: bool) -> list[str]:
    from reports_powerful.fin1 import _cr

    if not any(by.values()):
        return ["Nobody owes money for these filters — no calls today."]
    out = [f"Call {t['call_now']} customer(s) today about {_cr(t['call_now_amount'])} that is past its due date."]
    if by["Call now"]:
        top = by["Call now"][0]
        out.append(f"Start with {top['customer']} ({top['flat']}): {_cr(top['overdue'])} overdue, "
                   f"oldest bill {top['oldest_age']} days.")  # fmt: skip
    out.append(f"{t['this_week']} more fall due this week; {t['watch']} to watch in the next 30 days.")
    out.append(f"{t['promises']} promise note(s) recorded. {NO_PROMISE}, so missed promises cannot be counted.")
    if not p5:
        out.append("You see the Account share only.")
    return out
