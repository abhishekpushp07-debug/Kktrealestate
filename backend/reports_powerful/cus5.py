"""CUS-5 Cancellations, Transfers, Refunds & Waivers: what did we lose, move or give away, and what do we still owe
back? Cancellation and transfer rows are the classic cancelled-customers rows (reports_v3.customers2.cancelled);
refunds and waivers are their own records. REQ-811: an Account-only viewer gets only amounts that the records split
by share — refund rows with an Account bucket/split, waivers not against the P5 share; cancellation totals are not
split in the record, so their amount columns are not sent at all."""

from datetime import date

from db import db
from reports_powerful import base as B
from reports_v3 import customers2 as C2
from services import clock
from services.price_model import three_totals

DEFS = [
    ("Cancellations", "Bookings cancelled up to the as-of day, with what was received, kept (forfeited) and owed back."),
    ("Refunds owed", "Refund payable on a cancellation minus what has been paid (as in the classic report)."),
    ("Forfeited", "The deduction kept on cancellation."),
    ("Flat transfers", "Flat transfer (same customer): the booking moved to another flat; no money changes hands here."),
    ("Waivers ₹", "Approved waivers (credit notes) in the period."),
    ("Account-only view", ("Amounts the records do not split by share are not shown. Refunds show their Account part; "
                          "cancellation totals are not split in the record.")),
]  # fmt: skip


def _account_part(r: dict) -> int | None:
    if r.get("bucket"):
        return r.get("amount_paise") or 0 if r["bucket"] == "Account" else None
    sp = r.get("split")
    return sp.get("Account", 0) if sp else None


def _cubes5(cancels: list, transfers: list, refunds: list, waivers: list, p5: bool) -> None:
    """REQ-751: each row names the cubes it sums into (k_cube) and how the drill shows it (_d)."""
    link = lambda x, tab="": f"/bookings/{x['booking_id']}" + (f"?tab={tab}" if tab else "")
    for c in cancels:
        c["k_cube"] = ["cancel"] + ([k for k, f in (("owed", "refund_owed"), ("paid", "refund_paid"),
                                                     ("forfeit", "forfeited")) if c.get(f)] if p5 else [])  # fmt: skip
        figs = [["Received", c["received"], "pos"], ["Forfeited", c["forfeited"], ""],
                ["Refund owed", c["refund_owed"], "neg"], ["Refund paid", c["refund_paid"], "pos"]] if p5 else []  # fmt: skip
        c["_d"] = {"title": f"{c['customer'] or '—'} · {c['flat'] or ''}", "sub": f"Cancelled {c['date']} · {c['booking']}",
                   "link": link(c), "figs": figs}  # fmt: skip
    for t in transfers:
        t["k_cube"] = ["transfers"]
        t["_d"] = {"title": f"{t['customer'] or '—'} · {t['flat'] or ''}", "sub": f"{t['date']} · to {t['move']}",
                   "link": link(t), "figs": []}  # fmt: skip
    for r in refunds:
        r["k_cube"] = [] if p5 else {"Pending": ["owed"], "Paid": ["paid"]}.get(r["status"], [])
        r["_d"] = {"title": f"{r['customer'] or '—'} · {r['number']}", "sub": f"{r['kind']} · {r['status']}",
                   "link": link(r, "refunds"), "figs": [["Amount", r["amount"], ""]]}  # fmt: skip
    for w in waivers:
        w["k_cube"] = ["waivers"] if w["status"] == "Approved" else []
        w["_d"] = {"title": f"{w['customer'] or '—'} · {w['number']}", "sub": f"{w['status']} · {w['cn']}",
                   "link": link(w, "bills"), "figs": [["Amount", w["amount"], ""]]}  # fmt: skip


async def build(user: dict, f: dict) -> dict:
    p5, cid = B.sees_p5(user), user["company_id"]
    day = date.fromisoformat(f["as_of"]) if f.get("as_of") else clock.today()
    perms = set(user["permissions"])
    see_w = "reports.waiver_register.view" in perms
    scope = await B.bookings(user, {**f, "statuses": ["Cancelled", "Active", "Completed"], "as_of": None})
    ids = {r["id"] for r in scope}
    kind = {r["id"]: r["customer_type"] for r in scope}
    rows = [x for x in await C2.cancelled(user, {"as_of": day}) if x["booking_id"] in ids]
    ex = {b["id"]: b async for b in db.bookings.find(
        {"id": {"$in": [x["booking_id"] for x in rows]}},
        {"_id": 0, "id": 1, "pricing": 1, "cash_agreed_paise": 1, "account_agreed_paise": 1, "agreement_value_paise": 1,
         "other_charges.code": 1, "other_charges.total_paise": 1, "cancellation.by_name": 1, "transfers": 1})}  # fmt: skip
    cancels, transfers = [], []
    for x in rows:
        b = ex.get(x["booking_id"], {})
        base = {"booking_id": x["booking_id"], "booking": x["booking_number"], "customer_id": x["customer_id"],
                "customer": x["customer_name"], "customer_type": kind.get(x["booking_id"]), "flat": x["flat"],
                "tower": x.get("tower"), "date": x["event_date"], "reason": x["reason"]}  # fmt: skip
        if x["kind"] == "Cancelled":
            row = base | {"by": (b.get("cancellation") or {}).get("by_name") or "—", "k_kind": "cancel"}
            if p5:
                row |= {"deal": three_totals(b)["total_deal_value_paise"], "received": x["received"],
                        "forfeited": x["forfeit"], "refund_owed": x["refund_pending"], "refund_paid": x["refund_paid"],
                        "refund_payable": x["refund_payable"]}  # fmt: skip
            cancels.append(row)
        else:
            t = next((t for t in b.get("transfers") or [] if clock.day_of(t.get("at")) == x["event_date"]), {})
            transfers.append(base | {"label": "Flat transfer (same customer)", "move": x["new_flat"],
                                     "by": t.get("by_name") or "—", "k_kind": "transfer"})  # fmt: skip
    refunds = []
    async for r in db.refunds.find({"booking_id": {"$in": list(ids)}}, {"_id": 0}).sort("created_at", 1):
        amt = (r.get("amount_paise") or 0) if p5 else _account_part(r)
        if not p5 and not amt:
            continue
        refunds.append({"booking_id": r["booking_id"], "booking": r.get("booking_number"), "customer": r.get("customer_name"),
                        "customer_id": r.get("customer_id"), "number": r.get("refund_number") or "—",
                        "kind": "Forfeiture" if r.get("kind") == "forfeiture" else "Refund", "status": r.get("status"),
                        "amount": amt, "due_by": r.get("due_by"), "paid_date": r.get("paid_date"),
                        "approved_by": r.get("approved_by_name") or "—", "k_kind": "refund",
                        **({"forfeited": r.get("deduction_paise") or 0} if p5 and r.get("kind") == "forfeiture" else {})})  # fmt: skip
    waivers = []
    if see_w:
        q = {"company_id": cid, "booking_id": {"$in": list(ids)}, "requested_on": {"$lte": day.isoformat()}}
        if f.get("from_date"):
            q["requested_on"]["$gte"] = f["from_date"]
        if f.get("to_date"):
            q["requested_on"]["$lte"] = min(f["to_date"], day.isoformat())
        async for w in db.waivers.find(q, {"_id": 0}).sort("requested_at", 1):
            if not p5 and (w.get("target") or {}).get("share") == "Cash":
                continue
            waivers.append({"booking_id": w["booking_id"], "booking": w["booking_number"], "customer": w.get("customer_name"),
                            "customer_id": w.get("customer_id"), "number": w["waiver_number"], "cn": w.get("cn_number") or "—",
                            "amount": w["amount_paise"], "reason": w.get("reason"), "status": w["status"],
                            "requested_by": w.get("requested_by_name") or "—", "approved_by": w.get("approved_by_name") or "—",
                            "against": w.get("target_label") if p5 else (w.get("target_label") or "").replace("P5", "").strip(),
                            "k_kind": "waiver"})  # fmt: skip
    pend = [r for r in refunds if r["status"] == "Pending"]
    paid = [r for r in refunds if r["status"] == "Paid"]
    _cubes5(cancels, transfers, refunds, waivers, p5)
    totals = {"cancellations": len(cancels), "transfers": len(transfers),
              "waivers": sum(w["amount"] for w in waivers if w["status"] == "Approved") if see_w else None,
              "waivers_n": sum(1 for w in waivers if w["status"] == "Approved")}  # fmt: skip
    if p5:
        totals |= {"refunds_owed": sum(c["refund_owed"] for c in cancels), "refunds_paid": sum(c["refund_paid"] for c in cancels),
                   "forfeited": sum(c["forfeited"] for c in cancels), "received": sum(c["received"] for c in cancels),
                   "refund_payable": sum(c["refund_payable"] for c in cancels)}  # fmt: skip
    else:
        totals |= {"refunds_owed": sum(r["amount"] for r in pend), "refunds_paid": sum(r["amount"] for r in paid)}
    ties = [{"check": "Σ refund records paid = refunds paid (classic)", "a": sum(r["amount"] for r in paid if r["kind"] == "Refund"),
             "b": totals["refunds_paid"]}] if p5 else []  # fmt: skip
    if p5:
        ties.append({"check": "received − forfeited = refund payable", "a": totals["received"] - totals["forfeited"],
                     "b": totals["refund_payable"]})  # fmt: skip
    for t in ties:
        t["ok"] = t["a"] == t["b"]
    key = lambda x: (x.get("customer_type") != "Regular", x.get("date") or "", B.uid(x))  # ORD3: final tie-breaker
    cancels.sort(key=key)  # ORD3: the detail rows / xlsx Data follow the same order as the lists
    transfers.sort(key=key)
    return {
        "code": "CUS-5",
        "name": "Cancellations, Transfers, Refunds & Waivers",
        "question": "What did we lose, move or give away, and what do we still owe back?",
        "account_only": not p5,
        "as_of": day.isoformat(),
        "waivers_visible": see_w,
        "totals": totals,
        "cancellations": cancels,
        "refunds": refunds,
        "transfers": transfers,
        "waivers": waivers,
        "ties": ties,
        "ties_ok": all(t["ok"] for t in ties),
        "insights": insights(totals, cancels, transfers, p5),
        "definitions": [{"term": a, "text": b} for a, b in DEFS if p5 or a != "Forfeited"],
        "items": cancels + transfers + refunds + waivers,
    }


def insights(t: dict, cancels: list, transfers: list, p5: bool) -> list[str]:
    from reports_powerful.fin1 import _cr

    if not (cancels or transfers):
        return ["No cancellations or flat transfers for these filters."]
    out = [(f"{t['cancellations']} booking(s) cancelled; {_cr(t['refunds_owed'])} is still owed back, "
           f"{_cr(t['refunds_paid'])} already refunded.")]  # fmt: skip
    if p5:
        out.append(f"{_cr(t['forfeited'])} was kept as forfeiture on cancellation.")
    out.append(f"{t['transfers']} flat transfer(s) — same customer, another flat.")
    if t["waivers"] is not None:
        out.append(f"{t['waivers_n']} approved waiver(s) gave away {_cr(t['waivers'])}.")
    if not p5:
        out.append("You see the Account share only; amounts not split by share are not shown.")
    return out
