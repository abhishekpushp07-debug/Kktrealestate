"""CUS-1 Customer 360 Statement Book: everything about one customer, or all of them. Every money figure is the FIN-1
per-booking money (base.money_of on the ledger summary), summed per customer; Regular first, then Family."""

from collections import defaultdict

from db import db
from reports_powerful import base as B
from reports_powerful import fin1
from services import clock
from services.price_model import three_totals

DEFS = [
    ("Total due", "What the customer still owes, share by share (= FIN-1 Balance due for the same filters)."),
    ("Advance held", "Money received beyond the bills raised, share by share."),
    ("Net position", "Total due − Advance held (= FIN-1 Net position)."),
    ("Three totals", "Total deal value, Agreement value (Account + GST) and P5 mode, as on the booking."),
    ("Plan billed / received", "Bills raised and money received as a % of the total deal."),
    ("Agreement", "Signed once the payment plan is accepted on the booking; otherwise Pending."),
    ("KYC", "The customer's KYC status. PAN and Aadhaar numbers are never shown here."),
    ("Family", "Customers in a Family group are listed after Regular customers, with their own totals."),
]
LABEL = {"DEMAND": "Bill", "OTHER_CHARGE_DEMAND": "Other-charge bill", "PAYMENT": "Receipt", "OTHER_CHARGE_PAYMENT":
         "Other-charge receipt", "WAIVER": "Waiver", "WAIVER_REVERSAL": "Waiver cancelled", "REFUND": "Refund",
         "REVERSAL": "Reversal", "CANCELLATION": "Cancellation"}  # fmt: skip
KEYS = ("deal", "billed", "received", "waived", "due", "advance", "net", "p5", "account", "other_received")


def _share(s: dict, p5: bool) -> dict:
    """Received and due per share from the ledger summary (P5 keys exist only for a P5 viewer)."""
    out = {
        "account_received": s.get("account_jama_paise", 0) - s.get("account_waived_paise", 0),
        "account_due": max(s.get("account_due_paise", 0), 0),
        "other_received": s.get("other_jama_paise", 0),
        "other_due": max(s.get("other_charges_due_paise", 0), 0),
    }
    if p5:
        out |= {
            "p5_received": s.get("cash_jama_paise", 0) - s.get("cash_waived_paise", 0),
            "p5_due": max(s.get("cash_due_paise", 0), 0),
        }
    return out


async def _extra(ids: list[str]) -> dict:
    proj = {"_id": 0, "id": 1, "pricing": 1, "cash_agreed_paise": 1, "account_agreed_paise": 1, "agreement_value_paise": 1,
            "other_charges.code": 1, "other_charges.total_paise": 1, "plan_acceptance.accepted_on": 1}  # fmt: skip
    return {b["id"]: b async for b in db.bookings.find({"id": {"$in": ids}}, proj)}


async def _customers(cid: str, ids: list[str]) -> dict:
    proj = {"_id": 0, "id": 1, "full_name": 1, "customer_code": 1, "phone": 1, "email": 1, "source": 1,
            "kyc_status": 1, "address_current.city": 1, "co_applicants.name": 1, "co_applicants.full_name": 1}  # fmt: skip
    return {c["id"]: c async for c in db.customers.find({"company_id": cid, "id": {"$in": ids}}, proj)}


async def build(user: dict, f: dict) -> dict:
    p5, cid = B.sees_p5(user), user["company_id"]
    lk = await B.lookups(cid)
    rows = await B.bookings(user, f)
    await B.apply_as_of(rows, f)
    ex = await _extra([r["id"] for r in rows])
    cs = await _customers(cid, list({r.get("customer_id") for r in rows}))
    per, items = {}, []
    for r in sorted(rows, key=lambda r: (r["booking_number"] or "", B.uid(r))):  # ORD4: first booking = lowest number
        m, s, e = B.money_of(r, p5), r.get("summary") or {}, ex.get(r["id"], {})
        t3 = three_totals({**e, **{k: r.get(k) for k in ("agreement_value_paise",)}})
        blk, prj = lk["blocks"].get(r["block_id"], {}), lk["projects"].get(r["project_id"], {})
        bk = {
            "booking_id": r["id"],
            "booking": r["booking_number"],
            "flat": (r.get("flat_snapshot") or {}).get("flat_number"),
            "tower_id": r["block_id"],
            "tower": blk.get("name", "—"),
            "project_id": r["project_id"],
            "project": prj.get("name", "—"),
            "status": r.get("status"),
            "agreement": "Signed" if (e.get("plan_acceptance") or {}).get("accepted_on") else "Pending",
            "agreement_value": t3["total_agreement_value_paise"],
            **({"deal_value": t3["total_deal_value_paise"], "p5_mode": t3["total_p5_paise"]} if p5 else {}),
            "plan_billed_pct": round(m["billed"] * 100 / m["deal"], 1) if m["deal"] else 0,
            "plan_received_pct": round(m["received"] * 100 / m["deal"], 1) if m["deal"] else 0,
            **{k: m[k] for k in KEYS},
            **_share(s, p5),
        }
        c = cs.get(r.get("customer_id")) or {}
        x = per.setdefault(r.get("customer_id"), {
            "customer_id": r.get("customer_id"),
            "customer": c.get("full_name") or r.get("customer_name"),
            "code": c.get("customer_code"),
            "phone": c.get("phone"),
            "email": c.get("email"),
            "city": (c.get("address_current") or {}).get("city"),
            "source": c.get("source"),
            "sales": lk["users"].get(r.get("sales_user_id"), "—"),
            "kyc": c.get("kyc_status") or "Pending",
            "co_applicants": [a.get("full_name") or a.get("name") for a in c.get("co_applicants") or [] if a],
            "customer_type": r["customer_type"],
            "bookings": [],
            **dict.fromkeys(KEYS, 0),
        })  # fmt: skip
        x["bookings"].append(bk)
        for k in KEYS:
            x[k] += m[k]
        items.append({**bk, "customer_id": x["customer_id"], "customer": x["customer"],
                      "k_type": r["customer_type"], "_sort": m["due"]})  # fmt: skip
    items.sort(key=lambda r: (r["customer"] or "", B.uid(r)))  # ORD3: detail rows / xlsx Data in one fixed order
    custs = sorted(per.values(), key=lambda c: (c["customer_type"] != "Regular", -c["due"], c["customer"] or ""))
    blocks = {}
    for c in custs:
        b = blocks.setdefault(
            c["customer_type"], {"type": c["customer_type"], "customers": 0, **dict.fromkeys(KEYS, 0)}
        )
        b["customers"] += 1
        for k in KEYS:
            b[k] += c[k]
    tot = {"customers": len(custs), "bookings": len(rows), **dict.fromkeys(KEYS, 0)}
    for c in custs:
        for k in KEYS:
            tot[k] += c[k]
    tot["advance_holders"] = sum(1 for c in custs if c["advance"] > 0)
    tot["family"] = sum(1 for c in custs if c["customer_type"] == "Family")
    tot["active"] = sum(1 for r in rows if r.get("status") == "Active")
    f1 = (await fin1.build(user, f))["totals"]
    ties = [
        {"check": "Total due = FIN-1 Balance due", "a": tot["due"], "b": f1["due"]},
        {"check": "Advance held = FIN-1 Advance held", "a": tot["advance"], "b": f1["advance"]},
        {"check": "Net position = FIN-1 Net position", "a": tot["net"], "b": f1["net"]},
        {"check": "Regular + Family = all customers", "a": sum(b["due"] for b in blocks.values()), "b": tot["due"]},
    ]
    for t in ties:
        t["ok"] = t["a"] == t["b"]
    return {
        "code": "CUS-1",
        "name": "Customer 360 Statement Book",
        "question": "Everything about one customer, or all of them, one page each.",
        "account_only": not p5,
        "as_of": f.get("as_of") or clock.today().isoformat(),
        "totals": tot,
        "blocks": [blocks[k] for k in ("Regular", "Family") if k in blocks],
        "customers": custs,
        "ties": ties,
        "ties_ok": all(t["ok"] for t in ties),
        "insights": insights(tot, custs, p5),
        "definitions": [{"term": a, "text": b} for a, b in DEFS if p5 or "P5" not in a + b],
        "items": items,
    }


def insights(t: dict, custs: list[dict], p5: bool) -> list[str]:
    if not custs:
        return ["No customers match these filters."]
    top = custs[0] if custs[0]["customer_type"] == "Regular" else max(custs, key=lambda c: c["due"])
    owing = sum(1 for c in custs if c["due"] > 0)
    out = [
        f"{t['customers']} customers hold {t['bookings']} bookings; {owing} of them owe money ({fin1._cr(t['due'])} in all).",
        f"{top['customer']} owes the most: {fin1._cr(top['due'])} across {len(top['bookings'])} booking(s).",
        f"{t['advance_holders']} customers have paid ahead: {fin1._cr(t['advance'])} held as advance.",
        f"{sum(1 for c in custs if c['kyc'] != 'Verified')} customers' KYC is not verified yet.",
    ]
    if t["family"]:
        out.append(f"{t['family']} Family customer(s) are listed after Regular customers, with their own totals.")
    if not p5:
        out.append("You see the Account share only.")
    return out


async def timeline(user: dict, f: dict, owner: dict[str, str]) -> list[dict]:
    """Bills and receipts of the given bookings ({booking_id: customer_id}), oldest first: the drill behind a card
    and the Statement Book pages. Account-only: the Account share's lines only, with its own running balance."""
    p5 = B.sees_p5(user)
    q = {"booking_id": {"$in": list(owner)}} | ({"date": {"$lte": f["as_of"]}} if f.get("as_of") else {})
    proj = {"_id": 0, "booking_id": 1, "date": 1, "seq": 1, "type": 1, "ref": 1, "note": 1, "category": 1, "mode": 1,
            "udhar_paise": 1, "jama_paise": 1, "udhar_account_paise": 1, "balance_paise": 1}  # fmt: skip
    out, bal = [], defaultdict(int)
    async for e in db.ledger_entries.find(q, proj).sort([("date", 1), ("seq", 1)]):
        bill, recd = e.get("udhar_paise") or 0, e.get("jama_paise") or 0
        if not p5:
            if e.get("category") == "Cash" or e.get("mode") == "Cash" or e["type"] == "AGREEMENT_CHANGE":
                continue
            if e["type"] in ("DEMAND", "CANCELLATION"):
                bill = e.get("udhar_account_paise") or 0
        if not (bill or recd):
            continue
        bal[e["booking_id"]] += bill - recd
        out.append({"booking_id": e["booking_id"], "customer_id": owner[e["booking_id"]], "date": e.get("date"),
                    "type": e["type"], "ref": e.get("ref"), "note": e.get("note") if p5 else None,
                    "bill": bill, "received": recd, "balance": bal[e["booking_id"]], "_sort": 0,
                    "_d": {"title": f"{LABEL.get(e['type'], e['type'])} {e.get('ref') or ''}".strip(), "sub": e.get("date"),
                           "link": f"/bookings/{e['booking_id']}?tab=ledger",
                           "figs": [["Bill", bill, ""], ["✓ Received", recd, "pos"], ["Balance", bal[e["booking_id"]], "neg"]]}})  # fmt: skip
    return out
