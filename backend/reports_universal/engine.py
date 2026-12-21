"""Phase R1 Universal report engine. Every figure is read from the existing report rows (reports_v3 customer-status
booking rows, three totals, R0 Family helper, cleared receipts, project loans) — no parallel money maths."""

import os
from collections import defaultdict
from contextvars import ContextVar
from datetime import date, timedelta

from db import db
from reports_v3 import three
from reports_v3.customers import customer_status
from reports_v3.registry import REGISTRY
from services import clock
from services import definitions as D
from services.family import family_ids

METHOD = {"CASH": "P5 mode", "NEFT_RTGS": "Bank transfer", "UPI": "UPI", "CHEQUE": "Cheque", "DD": "Other",
          "LOAN_DISBURSEMENT": "Home loan"}  # fmt: skip
BANDS = [
    "band_0_30",
    "band_31_60",
    "band_61_90",
    "band_90p",
]  # the customer-status row keys (same bands as outstanding-v2)
BAND_LABEL = {"band_0_30": "0–30 days", "band_31_60": "31–60 days", "band_61_90": "61–90 days", "band_90p": "90+ days"}
SECTIONS = [
    ("cover", "Cover"), ("contents", "Contents"), ("exec", "Executive summary"), ("money", "Money from all sources"),
    ("loan", "Bank project loan"), ("inventory", "Inventory"), ("collections", "Collections"),
    ("dues", "Dues & ageing"), ("advances", "Advances & refunds owed"), ("towers", "Project & tower pages"),
    ("customers", "Customer pages"), ("checks", "Data quality & checks"), ("definitions", "Definitions"),
]  # fmt: skip
NOT_OFFERED = ["GST", "Home loans by bank", "Sales", "Leads & pipeline", "Registration & possession"]
PRESETS = {
    "finance": ("Finance book", ["cover", "contents", "exec", "money", "loan", "collections", "dues", "advances", "definitions"]),
    "inventory": ("Inventory book", ["cover", "contents", "exec", "inventory", "towers", "definitions"]),
    "project": ("Whole-project book", [k for k, _ in SECTIONS]),
    "company": ("Whole-company book", [k for k, _ in SECTIONS if k != "customers"]),
    "customer": ("Customer book", ["cover", "contents", "customers"]),
}  # fmt: skip
DEFINITIONS = [
    ("Total deal value", "Total agreement value + Total P5 mode."),
    ("Total agreement value", "Account part of the deal plus its GST."),
    ("Total P5 mode", "The P5 part of the deal (no GST)."),
    ("Bills raised", "What has been billed so far by plan and construction stage."),
    ("Received", "Cleared receipts: P5 mode · Account (self) · Home-loan disbursement."),
    ("Balance due", "Bills raised − received, never below 0. Includes other charges (with GST)."),
    (
        "Instalment dues",
        "The plan-instalment part of the balance due — what Customer status shows; other charges excluded.",
    ),
    ("Bridge", "Balance due incl. other charges = Instalment dues + Other-charges balance (checked in the tie-out)."),
    ("Waived", "An approved waiver / credit note settles part of a bill; it is not money received and has no receipt."),
    ("Advance", "Received beyond bills raised; never shown as a negative due."),
    ("Refunds owed", "Refund payable on cancelled bookings, not yet refunded."),
    ("Money from all sources", "Customer receipts + family + bank project-loan disbursements."),
    ("Regular / Family", "Family = customers in the Family list (R0); every summary shows Regular / Family / All."),
]


async def _stamp(cid: str) -> str:
    from routers.reports_v3 import _data_stamp

    return await _data_stamp(REGISTRY["customer-status"], cid)


def flat_type(code: str | None) -> str:
    return (code or "—").split("-")[0]


def _in(v, sel):
    return not sel or v in sel


# ---- JRN-282: money scale (whole view: screen sentences, PDF, Excel) and compare-with ----------------------------
SCALE = ContextVar("r1_scale", default="exact")
SCALES = {"cr": (10**9, "Cr"), "l": (10**7, "L")}  # paise per unit
COMPARE = {"last_month": "last month", "last_quarter": "last quarter", "last_fy": "last FY", "custom": "custom date"}


def set_scale(f: dict) -> None:
    SCALE.set(f.get("scale") if f.get("scale") in SCALES else "exact")


def money(paise, blank_zero=False) -> str:
    """₹ Cr / ₹ L at two decimals, or exact full rupees (the default)."""
    from services.pdf import inr

    sc = SCALES.get(SCALE.get())
    if paise is None or not sc or (blank_zero and not paise):
        return inr(paise, blank_zero)
    return f"{'-' if paise < 0 else ''}₹{abs(paise) / sc[0]:,.2f} {sc[1]}"


def divisor() -> int:
    """Excel: paise → the unit shown (rupees for exact)."""
    return SCALES.get(SCALE.get(), (100,))[0]


def compare_date(f: dict, as_of: date) -> date | None:
    """The as-of date of the comparison: the end of the previous month / quarter / FY (Apr–Mar), or a custom day."""
    c = f.get("compare")
    if c == "last_month":
        return as_of.replace(day=1) - timedelta(days=1)
    if c == "last_quarter":
        return date(as_of.year, (as_of.month - 1) // 3 * 3 + 1, 1) - timedelta(days=1)
    if c == "last_fy":
        return date(as_of.year if as_of.month >= 4 else as_of.year - 1, 3, 31)
    if c == "custom" and f.get("compare_date"):
        d = date.fromisoformat(f["compare_date"])
        return d if d < as_of else None
    return None


async def compare_dataset(user: dict, f: dict, ds: dict) -> dict | None:
    d = compare_date(f, date.fromisoformat(ds["as_of"]))
    return await dataset(user, {**f, "as_of": d.isoformat()}) if d else None


FAST = os.environ.get("KKT_FAST_REPORTS", "on") != "off"  # 5S S2-R switch: off = rebuild the dataset on every call


async def dataset(user: dict, f: dict) -> dict:
    """5S S2-R: one dataset per viewer + filters + as-of + data stamps, shared by hub figures, Universal run, the
    everyday reports and books (single-flight). Each caller gets its own copy, so no caller can change another's."""
    from core.company_scope import stable_order

    with stable_order():  # ORD1: rows with equal sort keys come back the same way on every run
        return await _shared_dataset(user, f)


async def _shared_dataset(user: dict, f: dict) -> dict:
    if not FAST:
        return await _dataset(user, f)
    import json

    from services import ttlcache
    from services.inventory import can_see_real

    stamp = await _stamp(user["company_id"])
    any_write = await ttlcache.data_stamp()  # moves on every business write (loans, progress, refunds included)
    layer = "real" if can_see_real(user) else "display"
    key = (f"udset:{ttlcache.scope_key(user)}:{user['id']}:{layer}:{clock.today()}:{stamp}:{any_write}:"
           f"{json.dumps(f, sort_keys=True, default=str)}")  # fmt: skip
    ds = await ttlcache.cached(key, 600, lambda: _dataset(user, f), stamped=True, stamp=stamp, local=True)
    return ttlcache.own_copy(ds)  # every caller gets its own containers; the cached one is never touched


async def _dataset(user: dict, f: dict) -> dict:
    cid = user["company_id"]
    as_of = date.fromisoformat(f["as_of"]) if f.get("as_of") else clock.today()
    stamp = await _stamp(cid)
    rows = [dict(r) for r in await customer_status(user, {"as_of": as_of, "stamp": stamp})]
    await three.enrich(rows)
    fam = await family_ids(cid)
    ftype = {
        x["id"]: flat_type(x.get("flat_type_code"))
        async for x in db.flats.find({"company_id": cid}, {"_id": 0, "id": 1, "flat_type_code": 1})
    }
    out = []
    for r in rows:
        r["family"] = r.get("customer_id") in fam
        r["customer_type"] = "Family" if r["family"] else "Regular"
        r["flat_type"] = ftype.get(r.get("flat_id"), "—")
        if not r.get("live") and not f.get("include_cancelled"):
            continue
        if not (_in(r.get("project_id"), f.get("projects")) and _in(r.get("tower_id"), f.get("towers"))
                and _in(r["customer_type"], f.get("customer_type")) and _in(r.get("sales_id"), f.get("sales"))
                and _in(r.get("plan_id"), f.get("plans")) and _in(r.get("customer_id"), f.get("customers"))
                and _in(r["flat_type"], f.get("flat_types"))):  # fmt: skip
            continue
        if f.get("due_above") and r["total_due"] < round(float(f["due_above"]) * 100):
            continue
        if f.get("overdue_days") and (r.get("days_overdue") or 0) <= int(f["overdue_days"]):
            continue
        out.append(r)
    bids = [r["booking_id"] for r in out]
    from services.agreement import status_map

    ags = await status_map(bids)  # 3A REQ-542: shown only; no total reads them
    for r in out:
        r["agreement_status"] = ags.get(r["booking_id"])
    pq = {
        "company_id": cid,
        "booking_id": {"$in": bids},
        **D.received_match(f.get("receipt_from"), f.get("receipt_to")),
    }
    pays = await db.payments.find(
        pq, {"_id": 0, "id": 1, "booking_id": 1, "amount_paise": 1, "payment_mode_code": 1, "payment_category": 1,
             "payment_date": 1, "receipt_number": 1, "instrument": 1, "status": 1, "created_at": 1}).to_list(None)  # fmt: skip
    if f.get("methods"):
        pays = [p for p in pays if METHOD.get(p["payment_mode_code"], "Other") in f["methods"]]
    await attach_documents(cid, pays)
    fq = {"company_id": cid, **({"project_id": {"$in": f["projects"]}} if f.get("projects") else {}),
          **({"block_id": {"$in": f["towers"]}} if f.get("towers") else {})}  # fmt: skip
    flats = await db.flats.find(fq, {"_id": 0, "id": 1, "flat_number": 1, "floor_id": 1, "floor": 1, "block_id": 1, "status": 1,
                                     "flat_type_code": 1, "saleable_sqft": 1, "price_paise": 1}).to_list(None)  # fmt: skip
    if f.get("flat_types"):
        flats = [x for x in flats if flat_type(x.get("flat_type_code")) in f["flat_types"]]
    blocks = {
        b["id"]: b async for b in db.blocks.find({"company_id": cid}, {"_id": 0, "id": 1, "name": 1, "project_id": 1})
    }
    projects = {p["id"]: p["name"] async for p in db.projects.find({"company_id": cid}, {"_id": 0, "id": 1, "name": 1})}
    loans = await db.project_loans.find({"company_id": cid}, {"_id": 0}).to_list(None)
    disb = await db.loan_disbursements.find({"company_id": cid}, {"_id": 0}).sort("date", 1).to_list(None)
    canc = [b async for b in db.bookings.find({"company_id": cid, "status": "Cancelled", "id": {"$nin": bids}},
            {"_id": 0, "id": 1, "booking_number": 1, "customer_name": 1, "block_id": 1, "cancellation": 1, "refund": 1})]  # fmt: skip
    refunds = {
        r["booking_id"]: r async for r in db.refunds.find({"booking_id": {"$in": [b["id"] for b in canc]}}, {"_id": 0})
    }
    for b in canc:
        b["refund"] = refunds.get(b["id"]) or {}
    progress = {
        x["block_id"]: (x.get("progress") or {}).get("percent")
        async for x in db.block_summaries.find(
            {"block_id": {"$in": list(blocks)}}, {"_id": 0, "block_id": 1, "progress": 1}
        )
    }
    return {"rows": out, "pays": pays, "flats": flats, "blocks": blocks, "projects": projects, "loans": loans,
            "disb": disb, "cancelled": canc, "family": fam, "progress": progress, "as_of": as_of.isoformat(),
            "stamp": stamp}  # fmt: skip


async def customer_detail(ds: dict) -> dict:
    """R1-V / REQ-499: per booking — flat facts, plan stages (bills), receipts, home loan, documents issued."""
    bids = [r["booking_id"] for r in ds["rows"]]
    fids = [r.get("flat_id") for r in ds["rows"]]
    flats = {x["id"]: x async for x in db.flats.find({"id": {"$in": fids}}, {"_id": 0, "id": 1, "floor": 1,
             "floor_label": 1, "carpet_sqft": 1, "flat_type_code": 1})}  # fmt: skip
    out = {b: {"stages": [], "receipts": [], "documents": [], "paid_total": 0} for b in bids}
    waived = defaultdict(int)  # demand number → approved waiver / credit note that settled it (not money received)
    async for w in db.waivers.find({"booking_id": {"$in": bids}, "status": "Approved"},
                                   {"_id": 0, "booking_id": 1, "settles": 1, "cn_number": 1, "waiver_number": 1,
                                    "approved_on": 1, "target_label": 1}):  # fmt: skip
        for s in w.get("settles") or []:
            waived[s["demand_number"]] += s["amount_paise"]
            out[w["booking_id"]]["receipts"].append({"date": w.get("approved_on"), "method": "Credit note", "share":
                (w.get("target_label") or "").replace(" share", "").replace("Cash", "P5 mode"), "amount": s["amount_paise"],
                "receipt": w.get("waiver_number"), "document": w.get("cn_number"), "status": "Waived", "waiver": True})  # fmt: skip
    async for d in db.demands.find(
        {"booking_id": {"$in": bids}, "voided": {"$ne": True}, "status": {"$ne": "Cancelled"}},
        {"_id": 0, "booking_id": 1, "milestone_name": 1, "installment_name": 1, "percent": 1, "total_demand_paise": 1,
         "paid_paise": 1, "demand_date": 1, "due_date": 1, "demand_number": 1, "milestone_seq": 1, "installment_seq": 1},
    ).sort([("milestone_seq", 1), ("installment_seq", 1)]):  # fmt: skip
        billed, paid = d.get("total_demand_paise") or 0, d.get("paid_paise") or 0
        wv = min(waived.get(d.get("demand_number"), 0), paid)
        out[d["booking_id"]]["paid_total"] += min(paid, billed)
        out[d["booking_id"]]["stages"].append({"stage": d.get("milestone_name") or d.get("installment_name") or "—",
            "pct": d.get("percent"), "billed": billed, "received": min(paid, billed) - wv, "waived": wv,
            "due": max(billed - paid, 0),
            "bill_date": d.get("demand_date"), "due_date": d.get("due_date"), "bill_no": d.get("demand_number")})  # fmt: skip
    for p in ds["pays"]:
        out[p["booking_id"]]["receipts"].append({"date": p.get("payment_date"), "method": METHOD.get(p["payment_mode_code"], "Other"),
            "share": "P5 mode" if p.get("payment_category") == "Cash" else "Account", "amount": p["amount_paise"],
            "receipt": p.get("receipt_number"), "document": p.get("document"), "status": p.get("status")})  # fmt: skip
    async for g in db.generated_documents.find(
        {"booking_id": {"$in": bids}, "deleted_at": None, "is_active": {"$ne": False}},
        {"_id": 0, "booking_id": 1, "type_name": 1, "number": 1, "generated_at": 1},
    ).sort("generated_at", 1):
        out[g["booking_id"]]["documents"].append(g)
    for v in out.values():
        v["receipts"].sort(key=lambda p: p.get("date") or "")
    hl = _hl(ds)
    for r in ds["rows"]:
        f = flats.get(r.get("flat_id")) or {}
        out[r["booking_id"]] |= {"floor": f.get("floor_label") or f.get("floor"), "carpet_sqft": f.get("carpet_sqft"),
                                 "type": f.get("flat_type_code") or r.get("flat_type"), "home_loan": hl.get(r["booking_id"], 0)}  # fmt: skip
    return out


BEFORE_SERIES = "— (before invoice series)"


async def attach_documents(cid: str, pays: list[dict]) -> None:
    """Invoice / P5 receipt number per receipt. Receipts posted before the company's series began never got one (and are
    not retro-numbered — that would break the GST series): they read '— (before invoice series)'."""
    docs, start = {}, None
    async for d in db.doc_numbers.find(
        {"company_id": cid}, {"_id": 0, "payment_id": 1, "number": 1, "allocated_at": 1}
    ):
        docs[d["payment_id"]] = d["number"]
        start = min(start or d["allocated_at"], d["allocated_at"])
    for p in pays:
        p["document"] = docs.get(p["id"]) or (
            BEFORE_SERIES if not start or (p.get("created_at") or "") < start else None
        )


def fy_period(f: dict) -> dict:
    """JRN-293: the method analysis defaults to the current FY (Apr 1 → as-of); an explicit period wins."""
    if f.get("receipt_from") or f.get("receipt_to"):
        return f
    a = date.fromisoformat(f["as_of"]) if f.get("as_of") else clock.today()
    start = date(a.year if a.month >= 4 else a.year - 1, 4, 1)
    return {**f, "receipt_from": start.isoformat(), "receipt_to": a.isoformat()}


async def cancelled_pays(user: dict, f: dict, ds: dict) -> list[dict]:
    """JRN-293: money received in the period on bookings cancelled since still counts in Collections — the method
    analysis takes it too, so Σ methods ties to Collections for the same period."""
    keep = [b for b in ds["cancelled"]
            if (not f.get("towers") or b.get("block_id") in f["towers"])
            and (not f.get("projects") or (ds["blocks"].get(b.get("block_id")) or {}).get("project_id") in f["projects"])]  # fmt: skip
    by = {b["id"]: b for b in keep}
    pays = await db.payments.find(
        {"company_id": user["company_id"], "booking_id": {"$in": list(by)},
         **D.received_match(f.get("receipt_from"), f.get("receipt_to"))},
        {"_id": 0, "id": 1, "booking_id": 1, "amount_paise": 1, "payment_mode_code": 1, "payment_date": 1,
         "receipt_number": 1, "instrument": 1, "created_at": 1}).to_list(None)  # fmt: skip
    if f.get("methods"):
        pays = [p for p in pays if METHOD.get(p["payment_mode_code"], "Other") in f["methods"]]
    await attach_documents(user["company_id"], pays)
    for p in pays:
        b = by[p["booking_id"]]
        blk = ds["blocks"].get(b.get("block_id")) or {}
        p["_row"] = {"project": ds["projects"].get(blk.get("project_id")), "customer_name": b.get("customer_name"),
                     "flat": f"{blk.get('name') or ''} (cancelled {b['booking_number']})"}  # fmt: skip
    return pays


async def cheque_status(user: dict, f: dict, ds: dict) -> list[dict]:
    """Cheque / DD receipts of the period by state (cleared / pending / bounced), by receipt day."""
    ids = [r["booking_id"] for r in ds["rows"]] + [b["id"] for b in ds["cancelled"]]
    q = {"company_id": user["company_id"], "booking_id": {"$in": ids},
         "payment_mode_code": {"$in": ["CHEQUE", "DD"]},
         "payment_date": {**({"$gte": f["receipt_from"]} if f.get("receipt_from") else {}),
                          **({"$lte": f["receipt_to"]} if f.get("receipt_to") else {})}}  # fmt: skip
    if not q["payment_date"]:
        q.pop("payment_date")
    g = defaultdict(lambda: [0, 0])
    async for p in db.payments.find(q, {"_id": 0, "status": 1, "amount_paise": 1}):
        g[p.get("status") or "—"][0] += 1
        g[p.get("status") or "—"][1] += p["amount_paise"]
    return [{"state": k, "count": g[k][0], "amount": g[k][1]} for k in ("Cleared", "Pending", "Bounced") if k in g]


SUM_KEYS = ["total_deal_value", "total_agreement_value", "total_p5", "bills_raised", "cash_received",
            "account_received", "total_due", "advance_total", "overdue_amount", *BANDS]  # fmt: skip


def totals(rows: list[dict], pays_by_booking: dict | None = None) -> dict:
    t = {k: sum(r.get(k) or 0 for r in rows) for k in SUM_KEYS}
    hl = sum((pays_by_booking or {}).get(r["booking_id"], 0) for r in rows)
    t |= {"units": len(rows), "home_loan": hl, "account_self": t["account_received"] - hl,
          "received": t["cash_received"] + t["account_received"], "area_sqft": 0}  # fmt: skip
    return t


def three_lines(rows, hl):
    reg = [r for r in rows if not r["family"]]
    fam = [r for r in rows if r["family"]]
    return {"Regular": totals(reg, hl), "Family": totals(fam, hl), "All": totals(rows, hl)}


def _hl(ds):
    m = defaultdict(int)
    for p in ds["pays"]:
        if p["payment_mode_code"] == "LOAN_DISBURSEMENT":
            m[p["booking_id"]] += p["amount_paise"]
    return m


def refunds_owed(ds) -> list[dict]:
    out = []
    for b in ds["cancelled"]:
        c, rf = b.get("cancellation") or {}, b.get("refund") or {}
        owed = (c.get("refund_paise") or 0) - (rf.get("amount_paise") or 0 if rf.get("status") == "Paid" else 0)
        if owed > 0:
            out.append({"booking_number": b["booking_number"], "customer_name": b.get("customer_name"), "owed": owed,
                        "booking_id": b["id"], "block_id": b.get("block_id")})  # fmt: skip
    return out


def by_tower(ds) -> list[dict]:
    hl, g = _hl(ds), defaultdict(list)
    for r in ds["rows"]:
        g[r["tower_id"]].append(r)
    fl = defaultdict(list)
    for x in ds["flats"]:
        fl[x["block_id"]].append(x)
    out = []
    for bid in sorted(
        set(g) | set(fl),
        key=lambda b: (ds["blocks"].get(b, {}).get("project_id") or "", ds["blocks"].get(b, {}).get("name") or ""),
    ):
        rows, flats = g.get(bid, []), fl.get(bid, [])
        t = totals(rows, hl)
        booked = {r["flat_id"] for r in rows}
        blk = ds["blocks"].get(bid, {})
        t |= {"tower_id": bid, "tower": blk.get("name", "—"), "project_id": blk.get("project_id"),
              "project": ds["projects"].get(blk.get("project_id"), "—"), "flats": len(flats),
              "sold_regular": sum(1 for r in rows if not r["family"]), "sold_family": sum(1 for r in rows if r["family"]),
              "hold": sum(1 for x in flats if x["status"] == "Hold"),
              "remaining": sum(1 for x in flats if x["status"] == "Available" and x["id"] not in booked),
              "area_sqft": round(sum(x.get("saleable_sqft") or 0 for x in flats if x["id"] in booked)),
              "progress_pct": (ds.get("progress") or {}).get(bid),
              "refunds_owed": sum(x["owed"] for x in refunds_owed(ds) if x.get("block_id") == bid),
              "unsold_value": sum(x.get("price_paise") or 0 for x in flats if x["status"] == "Available")}  # fmt: skip
        out.append(t)
    return out


def collapse(towers: list[dict]) -> tuple[list[dict], str | None]:
    """REQ-500: towers with nothing booked collapse into one line."""
    live = [t for t in towers if t["units"]]
    empty = [t for t in towers if not t["units"]]
    if not empty:
        return live, None
    names = ", ".join(t["tower"] for t in empty)
    return live, f"{names}: {sum(t['flats'] for t in empty):,} flats, none booked"


def by_month(pays) -> list[dict]:
    m = defaultdict(lambda: {"P5 mode": 0, "Account": 0, "Home loan": 0})
    for p in pays:
        k = (p.get("payment_date") or "")[:7]
        lane = (
            "Home loan"
            if p["payment_mode_code"] == "LOAN_DISBURSEMENT"
            else "P5 mode"
            if p.get("payment_category") == "Cash"
            else "Account"
        )
        m[k][lane] += p["amount_paise"]
    return [{"month": k, **v} for k, v in sorted(m.items())]


def by_method(pays) -> list[dict]:
    m = defaultdict(lambda: [0, 0])
    for p in pays:
        k = METHOD.get(p["payment_mode_code"], "Other")
        m[k][0] += 1
        m[k][1] += p["amount_paise"]
    return [{"method": k, "count": c, "amount": a} for k, (c, a) in sorted(m.items(), key=lambda x: -x[1][1])]


def mon(ym: str) -> str:
    return date.fromisoformat(ym + "-01").strftime("%b %Y") if len(ym) == 7 else ym


def pct(a, b):
    return round(100 * a / b, 1) if b else 0.0


def compare_insight(t: dict, t0: dict, label: str, when: str) -> str:
    def move(name, a, b):
        d = a - b
        way = "up" if d > 0 else "down" if d < 0 else "unchanged"
        return f"{name} {way}" + (f" {inr(abs(d))} ({abs(pct(d, b))} %)" if d else "") + f" to {inr(a)}"

    inr = money
    return (
        f"Since {label} ({when}): {move('received', t['received'], t0['received'])}; "
        f"{move('balance due', t['total_due'], t0['total_due'])}; {t['units'] - t0['units']:+,} flats booked."
    )


def mtd_compare(pays: list[dict], as_of: str) -> tuple[str, int, str, int] | None:
    """R1-V #6: a part month is compared like for like — 1..d of this month vs 1..d of last month."""
    d = date.fromisoformat(as_of)
    first = d.replace(day=1)
    prev_first = (first - timedelta(days=1)).replace(day=1)
    prev_end = prev_first + timedelta(days=min(d.day, (first - prev_first).days) - 1)
    a = b = 0
    for p in pays:
        pd = p.get("payment_date") or ""
        if first.isoformat() <= pd <= d.isoformat():
            b += p["amount_paise"]
        elif prev_first.isoformat() <= pd <= prev_end.isoformat():
            a += p["amount_paise"]
    span = f"1–{d.day}" if d.day > 1 else "1"
    return (
        f"{first:%b %Y} so far ({span} {first:%b})",
        b,
        f"the same days of {prev_first:%b %Y} ({span} {prev_first:%b})",
        a,
    )


def insights(t: dict, towers: list[dict], rows: list[dict], months: list[dict], pays=None, as_of=None) -> list[str]:
    """REQ-496: fixed rules → up to five sentences."""
    inr = money

    s = []
    if t["bills_raised"]:
        s.append(
            f"Collection rate {pct(t['received'], t['bills_raised'])} %: {inr(t['received'])} received against {inr(t['bills_raised'])} billed."
        )
    if t["total_due"]:
        top = sorted(rows, key=lambda r: -r["total_due"])[:3]
        s.append(
            f"{len(top)} customers hold {pct(sum(r['total_due'] for r in top), t['total_due'])} % of the balance due ({inr(t['total_due'])})."
        )
    if t["overdue_amount"]:
        old = f"; {inr(t['band_90p'])} of it is more than 90 days old" if t["band_90p"] else ", none older than 90 days"
        s.append(f"{inr(t['overdue_amount'])} is overdue{old}.")
    full_month = as_of is None or (date.fromisoformat(as_of) + timedelta(days=1)).day == 1
    if pays is not None and not full_month:
        last, b, prev, a = mtd_compare(pays, as_of)
        if a:
            way = "above" if b >= a else "below"
            s.append(f"Collections in {last} were {inr(b)}, {abs(pct(b - a, a))} % {way} {prev}.")
    elif len(months) >= 2:
        a, b = (sum(v for k, v in m.items() if k != "month") for m in months[-2:])
        if a:
            way = "above" if b >= a else "below"
            last, prev = mon(months[-1]["month"]), mon(months[-2]["month"])
            s.append(f"Collections in {last} were {inr(b)}, {abs(pct(b - a, a))} % {way} {prev}.")
    unsold = sum(x.get("unsold_value", 0) for x in towers)
    if unsold:
        s.append(
            f"Unsold stock is worth {inr(unsold)} at list price across {sum(x['remaining'] for x in towers):,} available flats."
        )
    return s[:5]
