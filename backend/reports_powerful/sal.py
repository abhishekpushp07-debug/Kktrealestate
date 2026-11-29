"""A6 SAL-1…5 Powerful Sales & Bookings. Read-only: rows come from the classic providers (reports_v3.bookings base /
health, reports_v3.inventory velocity) and the classic discount-register / sales-team rules, so each figure ties."""

import asyncio
from collections import defaultdict

from db import db
from deps import report_scope_filter
from reports_powerful import base as B
from reports_powerful import enq as ENQ
from reports_powerful import inv as INV
from reports_v3 import bookings as BK
from reports_v3 import inventory as IV
from services import clock
from services import discount as DSC
from services.pdf import inr

LIVE = ("Active", "Completed")
INV_PERM = "reports.inventory.view"


def _pct(a, b, d=1) -> float:
    return round(100 * a / b, d) if b else 0


def _shell(code, name, q, user, defs, **kw):
    return INV._shell(code, name, q, user, defs, **kw)


def _period(f: dict) -> tuple[str, str]:
    return f.get("from_date") or "0000-01-01", f.get("to_date") or clock.today_iso()


def _keep(rows: list, f: dict, day: str = "booking_date") -> list[dict]:
    a, b = _period(f)
    return [r for r in rows if (not f.get("projects") or r.get("project_id") in f["projects"])
            and (not f.get("towers") or r.get("tower_id") in f["towers"])
            and (not f.get("sales") or r.get("sales_id") in f["sales"]) and a <= (r.get(day) or "")[:10] <= b]  # fmt: skip


def _value(p5: bool, ex: dict):
    """₹ booked: the total before GST for P5 viewers, the Agreement value (Account share) otherwise (REQ-891)."""

    def v(r):
        if p5:
            return r["agreement_value"]
        b = ex.get(r["booking_id"]) or {}
        return b["account_agreed_paise"] if b.get("cash_agreed_paise") else r["agreement_value"]

    return v


def _bk_item(r: dict, cubes: list, sub: str) -> dict:
    return {"booking_id": r["booking_id"], "booking_number": r["booking_number"], "k_cube": cubes,
            "_d": {"title": f"{r['booking_number']} · {r['customer_name']}", "sub": sub,
                   "link": f"/bookings/{r['booking_id']}", "figs": []}}  # fmt: skip


REG = ("booking_id", "booking_number", "booking_date", "customer_name", "project", "tower", "flat", "flat_type", "area",
       "agreement_state", "signed_on", "days_to_sign", "days_pending", "booking_status", "sales_person", "broker")  # fmt: skip


# ---------- SAL-1 Booking Register (merges booking-register) ----------
async def sal1(user: dict, f: dict) -> dict:
    p5 = B.sees_p5(user)
    ctx = await INV._ctx(user, "booking-register")
    rows = _keep(await BK.register(user, ctx), f)
    val = _value(p5, await BK._extras(user, ctx))
    live = [r for r in rows if r["booking_status"] in LIVE]
    booked = sum(val(r) for r in live)
    signed = sum(r["agreement_state"] == "Signed" for r in live)
    m0 = clock.today_iso()[:7]
    months: dict = defaultdict(lambda: {"units": 0, "value": 0})
    for r in live:
        months[r["month"]]["units"] += 1
        months[r["month"]]["value"] += val(r)
    monthly = [{"month": k, **v} for k, v in sorted(months.items())][-24:]
    reg = [{k: r.get(k) for k in REG} | {"value": val(r)} | ({"list_value": r["list_value"], "discount": r["discount"]}
           if p5 else {}) for r in rows]  # fmt: skip
    pend = sorted([x for x in reg if x["booking_status"] in LIVE and x["agreement_state"] == "Pending"],
                  key=lambda x: -(x["days_pending"] or 0))  # fmt: skip
    days = [r["days_to_sign"] for r in live if r["days_to_sign"] is not None]
    totals = {"bookings": len(live), "booked": booked, "avg_ticket": round(booked / len(live)) if live else 0,
              "signed_pct": _pct(signed, len(live)), "signed": signed, "pending": len(live) - signed,
              "cancelled": sum(r["booking_status"] == "Cancelled" for r in rows), "this_month": months[m0]["units"],
              "this_month_value": months[m0]["value"], "avg_days_to_sign": round(sum(days) / len(days), 1) if days else None}  # fmt: skip
    if p5:
        totals |= {"list_value": sum(r["list_value"] for r in live), "discount": sum(r["discount"] for r in live)}
    items = [_bk_item(r, [*(["bookings", r["agreement_state"].lower()] if r["booking_status"] in LIVE else ["cancelled"])],
                      f"{r['booking_status']} · {r['agreement_state']} · {r['sales_person']}") for r in rows]  # fmt: skip
    pairs = [("₹ booked = Σ register (live)", booked, sum(x["value"] for x in reg if x["booking_status"] in LIVE)),
             ("Bookings = live register rows", len(live), sum(x["booking_status"] in LIVE for x in reg)),
             ("Σ monthly bars = bookings", sum(m["units"] for m in months.values()), len(live))]  # fmt: skip
    vname = "₹ booked (total before GST)" if p5 else "₹ booked (Agreement value)"
    defs = [("Bookings", "Live bookings (Active + Completed) booked in the period; cancelled ones are counted apart."),
            (vname, "Σ of the live bookings, as in the classic booking-register."),
            ("Average ticket", "₹ booked ÷ bookings."),
            ("Agreement signed %", "Live bookings whose payment plan was accepted (agreement signed) ÷ live bookings.")]  # fmt: skip
    ins = [f"{len(live)} live bookings worth {inr(booked)}; {totals['cancelled']} cancelled.",
           f"{len(live) - signed} agreements still pending."
           + (f" Signing takes {totals['avg_days_to_sign']} days on average." if days else "")]  # fmt: skip
    return _shell("SAL-1", "Booking Register", "What did we book, and are the agreements signed?", user, defs, pairs=pairs,
                  totals=totals, monthly=monthly, register=reg, pending=pend, items=items, insights=ins)  # fmt: skip


# ---------- SAL-2 Sales Summary & Velocity (merges sales-summary, sales-velocity) ----------
async def sal2(user: dict, f: dict) -> dict:
    p5 = B.sees_p5(user)
    ctx = await INV._ctx(user, "sales-summary")
    vperm = INV_PERM in user["permissions"]

    async def _vel():
        return await IV.velocity(user, await INV._ctx(user, "sales-velocity")) if vperm else None

    base, ex, vrows = await asyncio.gather(BK.base(user, ctx), BK._extras(user, ctx), _vel())
    rows = [r for r in _keep(base, f | {"towers": [], "sales": []}) if r["booking_status"] != "Cancelled"]
    val = _value(p5, ex)
    agg: dict = {}
    for r in rows:  # the classic sales-summary grain: month × project × flat type
        a = agg.setdefault((r["month"], r["project_id"], r["flat_type"]), {"month": r["month"], "project": r["project"],
                           "project_id": r["project_id"], "flat_type": r["flat_type"], "bookings": 0, "value": 0, "area": 0})  # fmt: skip
        a["bookings"] += 1
        a["value"] += val(r)
        a["area"] += r["area"]
    summary = sorted(agg.values(), key=lambda a: (a["month"], a["project"], a["flat_type"]))
    for a in summary:
        if p5:  # REQ-891: no average rate for a no-P5 viewer, not even the key
            a["avg_rate"] = round(a["value"] / a["area"]) if a["area"] else 0
    months: dict = defaultdict(lambda: {"units": 0, "value": 0})
    for a in summary:
        months[a["month"]]["units"] += a["bookings"]
        months[a["month"]]["value"] += a["value"]
    t0 = clock.today()
    last12 = [f"{(t0.year * 12 + t0.month - 1 - i) // 12}-{(t0.month - 1 - i) % 12 + 1:02d}" for i in range(11, -1, -1)]
    trend = [{"month": m, **months.get(m, {"units": 0, "value": 0})} for m in last12]
    by_pt: dict = defaultdict(lambda: {"bookings": 0, "value": 0, "area": 0})
    for a in summary:
        g = by_pt[(a["project"], a["flat_type"])]
        for k in ("bookings", "value", "area"):
            g[k] += a[k]
    by = [{"project": k[0], "flat_type": k[1], **g, **({"avg_rate": round(g["value"] / g["area"]) if g["area"] else 0} if p5 else {})}
          for k, g in sorted(by_pt.items())]  # fmt: skip
    vel = vt = None
    if vperm:  # REQ-892: the Velocity tab also needs the inventory permission
        vel = [r for r in vrows if (not f.get("projects") or r["project_id"] in f["projects"])
               and (not f.get("towers") or r["tower_id"] in f["towers"])]  # fmt: skip
        vt = {k: sum(r[k] for r in vel) for k in ("flats", "unsold", "m3", "m6", "m12")}
        vt |= IV.velocity_totals(vt, vel)
        for r in vel:
            r.pop("unsold_value", None)
    area = sum(a["area"] for a in summary)
    value = sum(a["value"] for a in summary)
    totals = {"units_month": months.get(t0.isoformat()[:7], {}).get("units", 0),
              "value_month": months.get(t0.isoformat()[:7], {}).get("value", 0), "units": len(rows), "value": value,
              "per_month": vt["per_month"] if vt else None, "months_left": vt["months_left"] if vt else None,
              "unsold": vt["unsold"] if vt else None}  # fmt: skip
    if p5:
        totals["avg_rate"] = round(value / area) if area else 0
    items = [_bk_item(r, [r["month"], *(["month"] if r["month"] == t0.isoformat()[:7] else [])],
                      f"{r['month']} · {r['flat_type']}") for r in rows]  # fmt: skip
    pairs = [("Σ summary bookings = bookings", sum(a["bookings"] for a in summary), len(rows)),
             ("Σ summary ₹ = Σ bookings", value, sum(val(r) for r in rows))]  # fmt: skip
    if vt:
        pairs.append(("Velocity unsold = Σ towers", vt["unsold"], sum(r["unsold"] for r in vel)))
    defs = [("Units this month · ₹ this month", "Bookings (not cancelled) booked this calendar month and their value."),
            ("Units per month", "Units booked in the last 6 months ÷ 6, per the classic sales-velocity rule."),
            ("Months of stock left", "Unsold flats (Available + Hold) ÷ units per month."),
            *([("Average rate", "Total before GST ÷ saleable sq ft of the same bookings.")] if p5 else [])]  # fmt: skip
    ins = [f"{totals['units_month']} units booked this month for {inr(totals['value_month'])}."]
    if vt:
        ins.append(f"At {vt['per_month']} units a month, {vt['unsold']} unsold flats last "
                   f"{vt['months_left'] if vt['months_left'] is not None else '—'} months.")  # fmt: skip
    return _shell("SAL-2", "Sales Summary & Velocity", "How fast are we selling, and how long will the stock last?", user,
                  defs, pairs=pairs, totals=totals, trend=trend, summary=summary, by_project_type=by, velocity=vel,
                  items=items, insights=ins)  # fmt: skip


# ---------- SAL-3 Discounts & Price Changes (merges discount-register, the rate-card history) ----------
async def _discounts(user: dict, f: dict) -> list[dict]:
    """The classic discount-register rows (live bookings booked in the period whose discount is recorded)."""
    a, b = _period(f)
    lk = await B.lookups(user["company_id"])
    q = {"company_id": user["company_id"], **report_scope_filter(user), "status": {"$in": list(LIVE)},
         "booking_date": {"$gte": a, "$lte": b}, **({"project_id": {"$in": f["projects"]}} if f.get("projects") else {}),
         **({"block_id": {"$in": f["towers"]}} if f.get("towers") else {})}  # fmt: skip
    users = {
        u["id"]: u.get("name")
        async for u in db.users.find({"company_id": user["company_id"]}, {"_id": 0, "id": 1, "name": 1})
    }
    out = []
    async for x in db.bookings.find(q, {"_id": 0, "id": 1, "booking_number": 1, "booking_date": 1, "customer_name": 1,
                                         "project_id": 1, "block_id": 1, "flat_snapshot.flat_number": 1,
                                         "agreement_value_paise": 1, "discount": 1, "discount_events": 1,
                                         "sales_user_id": 1}).sort("booking_date", 1):  # fmt: skip
        d = x.get("discount") or {}
        if d.get("status") != "recorded":
            continue
        sid = d.get("sales_user_id") or x.get("sales_user_id")
        if f.get("sales") and sid not in f["sales"]:
            continue
        ev = x.get("discount_events") or []
        given = DSC.total_given(x)
        out.append({"booking_id": x["id"], "booking_number": x["booking_number"], "booking_date": x["booking_date"],
                    "customer_name": x.get("customer_name"), "project": (lk["projects"].get(x["project_id"]) or {}).get("name"),
                    "flat": (x.get("flat_snapshot") or {}).get("flat_number"), "sales_id": sid, "sales_person": users.get(sid, "—"),
                    "list": d["list_paise"], "agreed": x["agreement_value_paise"], "discount": given,
                    "pct": round(100 * given / d["list_paise"], 2), "reason": d.get("reason") or "—",
                    "recorded_by": d.get("recorded_by_name") or users.get(d.get("recorded_by")) or "—",
                    "later_changes": "; ".join(f"{e['kind']}: {e['reason']}" for e in ev) or "—", "revisions": len(ev)})  # fmt: skip
    return out


async def _price_changes(user: dict, f: dict) -> list[dict]:
    """db.rate_cards in activation order per project, with the change vs the previous card per flat type."""
    q = {"company_id": user["company_id"], "activated_at": {"$ne": None},
         **({"project_id": {"$in": f["projects"]}} if f.get("projects") else {})}  # fmt: skip
    cards = await db.rate_cards.find(q, {"_id": 0, "id": 1, "project_id": 1, "name": 1, "status": 1, "effective_from": 1,
                                         "activated_at": 1, "applied_at": 1, "applied_count": 1, "rates": 1,
                                         "superseded_by": 1}).sort("activated_at", 1).to_list(None)  # fmt: skip
    types = {
        t["id"]: t.get("code") or t.get("name")
        async for t in db.flat_types.find({}, {"_id": 0, "id": 1, "code": 1, "name": 1})
    }
    lk = await B.lookups(user["company_id"])
    prev: dict = {}
    out = []
    for c in cards:
        before = prev.get(c["project_id"], {})
        lines = []
        for r in c.get("rates") or []:
            now, was = r.get("rate_per_sqft"), before.get(r["flat_type_id"])
            ch = None if was is None or now is None else now - was
            lines.append({"flat_type": types.get(r["flat_type_id"], "—"), "rate": now, "previous": was, "change": ch,
                          "change_pct": round(100 * ch / was, 2) if ch is not None and was else None})  # fmt: skip
        prev[c["project_id"]] = {r["flat_type_id"]: r.get("rate_per_sqft") for r in c.get("rates") or []}
        out.append({"id": c["id"], "project_id": c["project_id"], "project": (lk["projects"].get(c["project_id"]) or {}).get("name"),
                    "name": c["name"], "status": c["status"], "activated_on": clock.day_of(c["activated_at"]),
                    "effective_from": c.get("effective_from"), "applied_on": clock.day_of(c["applied_at"]) if c.get("applied_at") else None,
                    "applied_count": c.get("applied_count") or 0, "first": not before, "rates": lines})  # fmt: skip
    return out


def _lines(pc: list) -> list[dict]:
    return [
        {k: c[k] for k in ("project", "name", "activated_on", "applied_on", "applied_count")} | ln
        for c in pc
        for ln in c["rates"]
    ]


async def sal3(user: dict, f: dict) -> dict:
    p5 = B.sees_p5(user)
    pc = await _price_changes(user, f)
    changes = sum(not c["first"] for c in pc)
    defs_pc = [("Price changes", "Each rate card in activation order per project: rate per sq ft per flat type, the change "
                                 "against the card before it (₹ and %), when it was applied and to how many flats.")]  # fmt: skip
    if not p5:  # REQ-891: only the Price changes tab
        return _shell("SAL-3", "Discounts & Price Changes", "How have our prices changed?", user, defs_pc,
                      pairs=[("Rate-card changes = cards after the first", changes, len(pc) - len({c["project_id"] for c in pc}))],
                      totals={"rate_changes": changes, "cards": len(pc)}, price_changes=pc, price_lines=_lines(pc),
                      items=[],
                      insights=[f"{changes} rate-card changes across {len({c['project_id'] for c in pc})} projects."])  # fmt: skip
    rows = await _discounts(user, f)
    given = [r for r in rows if r["discount"] > 0]
    lst, disc = sum(r["list"] for r in rows), sum(r["discount"] for r in rows)
    groups: dict = defaultdict(lambda: {"bookings": 0, "list": 0, "discount": 0})
    for r in given:
        for key in (("Reason", r["reason"]), ("Sales person", r["sales_person"])):
            g = groups[key]
            g["bookings"] += 1
            g["list"] += r["list"]
            g["discount"] += r["discount"]
    by = [{"by": k[0], "group": k[1], **g, "pct": _pct(g["discount"], g["list"], 2)} for k, g in
          sorted(groups.items(), key=lambda x: (x[0][0], -x[1]["discount"]))]  # fmt: skip
    totals = {"discount": disc, "avg_pct": _pct(disc, lst, 2), "with_discount": len(given), "rate_changes": changes,
              "bookings": len(rows), "list": lst, "agreed": sum(r["agreed"] for r in rows), "cards": len(pc)}  # fmt: skip
    items = [
        _bk_item(r, ["discount", r["reason"], r["sales_person"]], f"{inr(r['discount'])} · {r['reason']}")
        for r in given
    ]
    pairs = [("Discount ₹ = Σ rows", disc, sum(r["discount"] for r in rows)),
             ("List − agreed = discount (no later changes)", sum(r["list"] - r["agreed"] for r in rows if not r["revisions"]),
              sum(r["discount"] for r in rows if not r["revisions"]))]  # fmt: skip
    defs = [("Discount ₹", "List price − agreed price, with later discount changes (the classic discount-register rule)."),
            ("Average discount %", "Σ discount ÷ Σ list price of the bookings with a recorded discount."),
            ("Recorded by", "The person who recorded the discount. There is no approver field."), *defs_pc]  # fmt: skip
    ins = [f"{len(given)} bookings carry a discount of {inr(disc)} ({totals['avg_pct']} % of list).",
           f"{changes} rate-card changes."]  # fmt: skip
    return _shell("SAL-3", "Discounts & Price Changes", "How much do we give away, and how have prices moved?", user, defs,
                  pairs=pairs, totals=totals, discounts=rows, groups=by, price_changes=pc, price_lines=_lines(pc), items=items,
                  insights=ins)  # fmt: skip


# ---------- SAL-4 Sales Team Performance (merges sales-team; leads → booked from ENQ-5) ----------
async def sal4(user: dict, f: dict) -> dict:
    p5 = B.sees_p5(user)
    a, b = _period(f)
    cid = user["company_id"]
    scope = {
        "company_id": cid,
        **report_scope_filter(user),
        **({"project_id": {"$in": f["projects"]}} if f.get("projects") else {}),
    }
    users = {u["id"]: u.get("name") async for u in db.users.find({"company_id": cid}, {"_id": 0, "id": 1, "name": 1})}
    g: dict = {}

    def row(uid):
        return g.setdefault(uid, {"sales_id": uid, "sales_person": users.get(uid, "Unassigned"), "bookings": 0, "booked": 0,
                                  "cancelled": 0, "received": 0, "leads": 0, "leads_booked": 0, "list": 0, "discount": 0})  # fmt: skip

    bks = await db.bookings.find({**scope, "status": {"$in": [*LIVE, "Cancelled"]}},
                                 {"_id": 0, "id": 1, "status": 1, "sales_user_id": 1, "booking_date": 1, "agreement_value_paise": 1,
                                  "account_agreed_paise": 1, "cash_agreed_paise": 1}).to_list(None)  # fmt: skip
    owner = {}
    for x in bks:
        if x["status"] in LIVE:
            owner[x["id"]] = x.get("sales_user_id")
        if a <= x["booking_date"] <= b:
            r = row(x.get("sales_user_id"))
            if x["status"] == "Cancelled":
                r["cancelled"] += 1
                continue
            r["bookings"] += 1
            r["booked"] += (
                x["agreement_value_paise"] if p5 or not x.get("cash_agreed_paise") else x["account_agreed_paise"]
            )
    pq = {**scope, "status": "Cleared", "payment_date": {"$gte": a, "$lte": b}, "booking_id": {"$in": list(owner)}}
    if not p5:
        pq["payment_category"] = {"$ne": "Cash"}  # the Account share (+ other charges) only
    async for p in db.payments.find(pq, {"_id": 0, "booking_id": 1, "amount_paise": 1}):
        row(owner[p["booking_id"]])["received"] += p["amount_paise"]
    if p5:
        for d in await _discounts(user, {"projects": f.get("projects"), "from_date": a, "to_date": b}):
            r = row(d["sales_id"])
            r["list"] += d["list"]
            r["discount"] += d["discount"]
    e5 = await ENQ.enq5(
        user, {"projects": f.get("projects") or [], "sources": [], "sales": [], "from_date": None, "to_date": None}
    )
    for t in e5["team"]:
        if t["owner_id"] in g or t["open"] + t["converted"] + t["lost"]:
            r = row(t["owner_id"])
            r["leads"] = t["open"] + t["converted"] + t["lost"]
            r["leads_booked"] = t["converted"]
    people = [r for r in g.values() if not f.get("sales") or r["sales_id"] in f["sales"]]
    for r in people:
        r["conv_pct"] = _pct(r["leads_booked"], r["leads"])
        r["avg_discount_pct"] = _pct(r.pop("discount"), r.pop("list"), 2) if p5 else None
        if not p5:
            r.pop("list", None), r.pop("discount", None), r.pop("avg_discount_pct", None)
    people.sort(key=lambda r: (-r["booked"], r["sales_person"]))
    totals = {"people": sum(1 for r in people if r["bookings"] or r["leads"]), "bookings": sum(r["bookings"] for r in people),
              "booked": sum(r["booked"] for r in people), "cancelled": sum(r["cancelled"] for r in people),
              "received": sum(r["received"] for r in people), "leads": sum(r["leads"] for r in people),
              "leads_booked": sum(r["leads_booked"] for r in people)}  # fmt: skip
    totals["conv_pct"] = _pct(totals["leads_booked"], totals["leads"])
    top = people[0] if people and people[0]["bookings"] else None
    totals["top"] = top["sales_person"] if top else "—"
    items = [{"k_cube": ["people", r["sales_person"]], "_d": {"title": r["sales_person"], "sub": f"{r['bookings']} bookings",
              "link": None, "figs": []}, **r} for r in people]  # fmt: skip
    pairs = [("Σ people bookings = total", sum(r["bookings"] for r in people), totals["bookings"]),
             ("Σ people ₹ booked = total", sum(r["booked"] for r in people), totals["booked"])]  # fmt: skip
    defs = [("Bookings · ₹ booked", "Live bookings each person booked in the period, as in the classic sales-team report"
                                    + ("." if p5 else "; ₹ is the Agreement value.")),
            ("Cancellations", "Their bookings of the period that are now cancelled."),
            ("Leads → booked %", "Their leads now Converted ÷ all their leads (the ENQ-5 team pipeline)."),
            ("Received ₹", "Cleared receipts in the period on their live bookings" + ("." if p5 else " (Account share).")),
            *([("Average discount %", "Σ discount ÷ Σ list price of their bookings with a recorded discount.")] if p5 else [])]  # fmt: skip
    ins = [f"{totals['top']} leads with the most ₹ booked." if top else "No bookings in the period.",
           f"{totals['leads_booked']} of {totals['leads']} leads booked ({totals['conv_pct']} %)."]  # fmt: skip
    return _shell("SAL-4", "Sales Team Performance", "Who sells, converts and collects best?", user, defs, pairs=pairs,
                  totals=totals, people=people, items=items, insights=ins)  # fmt: skip


# ---------- SAL-5 Booking Health (merges booking-health) ----------
async def sal5(user: dict, f: dict) -> dict:
    p5 = B.sees_p5(user)
    ctx = await INV._ctx(user, "booking-health")
    rows = _keep(await BK.health(user, ctx), f | {"from_date": None, "to_date": None})
    kyc = {c["id"]: c.get("kyc_status") async for c in db.customers.find(
        {"company_id": user["company_id"], "id": {"$in": list({r["customer_id"] for r in rows})}}, {"_id": 0, "id": 1, "kyc_status": 1})}  # fmt: skip
    out, bands = [], defaultdict(lambda: dict.fromkeys(BK.HEALTH, 0))
    for r in rows:
        why = r["why"] if p5 else " · ".join(x for x in r["why"].split(" · ") if "pts behind" not in x) or (
            "received behind billed" if r["gap"] > 5 else "on track")  # fmt: skip
        out.append({k: r.get(k) for k in ("booking_id", "booking_number", "customer_name", "project", "tower", "flat",
                                          "sales_person", "days_overdue", "agreement_state", "health")}
                   | {"why": why, "kyc": kyc.get(r["customer_id"]) or "Pending"} | ({"gap": r["gap"]} if p5 else {}))  # fmt: skip
        bands[(r["project"], r["tower"])][r["health"]] += 1
    c = {h: sum(x["health"] == h for x in out) for h in BK.HEALTH}
    totals = {"healthy": c["Healthy"], "watch": c["Watch"], "at_risk": c["At risk"], "live": len(out),
              "agreement_pending": sum(x["agreement_state"] == "Pending" for x in out),
              "kyc_incomplete": sum(x["kyc"] != "Verified" for x in out)}  # fmt: skip
    by = [{"project": k[0], "tower": k[1], **v} for k, v in sorted(bands.items())]
    key = {"Healthy": "healthy", "Watch": "watch", "At risk": "at_risk"}
    items = [_bk_item(x, [key[x["health"]], *(["agreement_pending"] if x["agreement_state"] == "Pending" else []),
                          *(["kyc_incomplete"] if x["kyc"] != "Verified" else [])], f"{x['health']} · {x['why']}") for x in out]  # fmt: skip
    pairs = [("Healthy + Watch + At risk = live bookings", sum(c.values()), len(out)),
             ("Σ tower bands = live bookings", sum(sum(v.values()) for v in bands.values()), len(out))]  # fmt: skip
    defs = [("At risk", "Instalments overdue over 60 days, or received trails billed by over 20 points (the classic rule)."),
            ("Watch", "Anything overdue, or received trails billed by over 5 points."),
            ("Healthy", "Neither."), ("Agreement pending", "Live bookings whose agreement is not signed yet."),
            ("KYC incomplete", "Live bookings whose customer's KYC is not Verified.")]  # fmt: skip
    ins = [f"{c['At risk']} bookings at risk, {c['Watch']} on watch, {c['Healthy']} healthy.",
           f"{totals['agreement_pending']} agreements pending; {totals['kyc_incomplete']} customers' KYC incomplete."]  # fmt: skip
    return _shell("SAL-5", "Booking Health", "Which bookings are healthy, on watch or at risk, and why?", user, defs,
                  pairs=pairs, totals=totals, rows=out, bands=by, items=items, insights=ins)  # fmt: skip


BUILDERS = {"SAL-1": sal1, "SAL-2": sal2, "SAL-3": sal3, "SAL-4": sal4, "SAL-5": sal5}
