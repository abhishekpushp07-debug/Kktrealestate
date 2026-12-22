"""Phase A1: Powerful reports · Financials. Money truth is the ledger's own booking summary (the same lines the classic
project-statement and the ledger tie-out read) plus services.definitions — no new money maths, only sums of those fields."""

import contextvars
from collections import defaultdict
from datetime import date

from db import db
from services import clock, refund_rule
from services import definitions as D
from services.booking_marks import Memo, mark
from services.family import family_ids

P5_PERM = "reports.cash_vs_account.view"  # REQ-748: without it every figure is the Account share only
FLOOR_BANDS = [("Ground–4", 0, 4), ("5–9", 5, 9), ("10–14", 10, 14), ("15+", 15, 999)]
FILTER_KEYS = ["projects", "towers", "flat_types", "floor_bands", "facing", "customer_type", "sales", "statuses"]


def uid(r: dict) -> tuple:
    """ORD1 (REQ-1860): the row's own identity, the final tie-breaker after a list's sort keys (a payment can be a
    Cleared and a Reversed row, so kind / day come along)."""
    return tuple(str(r.get(k) or "") for k in ("id", "booking_id", "receipt", "bill", "kind", "day", "date"))


def sees_p5(user: dict) -> bool:
    return P5_PERM in (user.get("permissions") or [])


def floor_band(floor) -> str:
    f = floor if isinstance(floor, int) else 0
    return next(n for n, lo, hi in FLOOR_BANDS if lo <= f <= hi)


async def lookups(cid: str) -> dict:
    projects = {
        p["id"]: p async for p in db.projects.find({"company_id": cid}, {"_id": 0, "id": 1, "code": 1, "name": 1})
    }
    blocks = {
        b["id"]: b
        async for b in db.blocks.find(
            {"company_id": cid}, {"_id": 0, "id": 1, "name": 1, "project_id": 1, "position": 1}
        )
    }
    users = {
        u["id"]: u.get("name") or u.get("email")
        async for u in db.users.find({"company_id": cid}, {"_id": 0, "id": 1, "name": 1, "email": 1})
    }
    return {"projects": projects, "blocks": blocks, "users": users}


def _sel(v, s):
    return not s or v in s


async def bookings(user: dict, f: dict) -> list[dict]:
    """Live (or chosen-status) bookings in the viewer's filters, each with its flat and customer type."""
    cid = user["company_id"]
    statuses = f.get("statuses") or D.LIVE_BOOKING_STATUSES
    day = f.get("as_of") if f.get("as_of") and f["as_of"] < clock.today().isoformat() else None
    if day and not f.get("statuses"):  # REQ-759: as it stood that day — a booking cancelled later was still live
        statuses = [*statuses, "Cancelled"]
    q = {"company_id": cid, "status": {"$in": statuses}}
    if f.get("projects"):
        q["project_id"] = {"$in": f["projects"]}
    if f.get("towers"):
        q["block_id"] = {"$in": f["towers"]}
    if f.get("sales"):
        q["sales_user_id"] = {"$in": f["sales"]}
    rows = await db.bookings.find(
        q,
        {
            "_id": 0,
            "id": 1,
            "booking_number": 1,
            "customer_id": 1,
            "customer_name": 1,
            "project_id": 1,
            "block_id": 1,
            "flat_id": 1,
            "status": 1,
            "booking_date": 1,
            "sales_user_id": 1,
            "summary": 1,
            "agreement_value_paise": 1,
            "other_charges.total_paise": 1,
            "flat_snapshot.flat_number": 1,
            "cancellation.at": 1,
            **{k: 1 for k in ("ledger_rev", "money_rev", "version", "updated_at")},  # A1-e: the row's change marker
        },
    ).to_list(None)
    if day:
        rows = [r for r in rows if (r.get("booking_date") or "") <= day and not _gone_by(r, day, f)]
    flats = {
        x["id"]: x
        async for x in db.flats.find(
            {"id": {"$in": [r["flat_id"] for r in rows]}},
            {"_id": 0, "id": 1, "floor": 1, "facing": 1, "flat_type_code": 1},
        )
    }
    fam = await family_ids(cid)
    out = []
    for r in rows:
        fl = flats.get(r.get("flat_id"), {})
        r["flat_type"] = (fl.get("flat_type_code") or "—").split("-")[0]
        r["floor_band"] = floor_band(fl.get("floor"))
        r["facing"] = fl.get("facing") or "—"
        r["customer_type"] = "Family" if r.get("customer_id") in fam else "Regular"
        if all(
            _sel(r[k], f.get(fk))
            for k, fk in (
                ("flat_type", "flat_types"),
                ("floor_band", "floor_bands"),
                ("facing", "facing"),
                ("customer_type", "customer_type"),
            )
        ):
            out.append(r)
    return out


def _gone_by(r: dict, day: str, f: dict) -> bool:
    if f.get("statuses") or r.get("status") != "Cancelled":
        return False
    return (clock.day_of((r.get("cancellation") or {}).get("at")) or "") <= day


def is_past(f: dict) -> bool:
    return bool(f.get("as_of")) and f["as_of"] < clock.today().isoformat()


async def ledger_summaries(ids: list[str], day: str) -> dict:
    """REQ-759: each booking's ledger totals from its rows dated on or before `day` — the same sums services.ledger
    writes into booking.summary (equal to it for today, every booking checked)."""
    out: dict = defaultdict(lambda: defaultdict(int))
    proj = {"_id": 0, "booking_id": 1, "type": 1, "category": 1, "udhar_paise": 1, "jama_paise": 1}
    proj |= {"udhar_cash_paise": 1, "udhar_account_paise": 1}
    async for r in db.ledger_entries.find({"booking_id": {"$in": ids}, "date": {"$lte": day}}, proj):
        s, u, j, c = out[r["booking_id"]], r.get("udhar_paise") or 0, r.get("jama_paise") or 0, r.get("category")
        s["total_udhar_paise"] += u
        s["total_jama_paise"] += j
        s["cash_udhar_paise"] += r.get("udhar_cash_paise") or 0
        s["account_udhar_paise"] += r.get("udhar_account_paise") or 0
        if c in ("Cash", "Account"):
            s[f"{c.lower()}_jama_paise"] += j
        if r["type"] == "OTHER_CHARGE_DEMAND":
            s["other_udhar_paise"] += u
        if r["type"] == "OTHER_CHARGE_PAYMENT":
            s["other_jama_paise"] += j
        if r["type"] in ("WAIVER", "WAIVER_REVERSAL"):
            s[{"Cash": "cash", "Account": "account"}.get(c, "other") + "_waived_paise"] += j - u
    for s in out.values():
        s["waived_paise"] = s["cash_waived_paise"] + s["account_waived_paise"] + s["other_waived_paise"]
    return out


async def apply_as_of(rows: list[dict], f: dict) -> None:
    """Swap each booking's ledger totals for the ones dated on or before the As-of day (deal stays the agreement)."""
    if not is_past(f):
        return
    ids = [r["id"] for r in rows]
    sums = await ledger_summaries(ids, f["as_of"])
    shares = await D.shares_as_of(ids, date.fromisoformat(f["as_of"]))  # per-share dues as of that day (A1-e)
    zero = dict.fromkeys(LEDGER_KEYS + SHARE_KEYS, 0)
    for r in rows:
        sh = {k: v for k, v in (shares.get(r["id"]) or {}).items() if k in SHARE_KEYS}
        r["summary"] = {**(r.get("summary") or {}), **zero, **sums.get(r["id"], {}), **sh}


SHARE_KEYS = ("cash_due_paise", "account_due_paise", "other_charges_due_paise")
LEDGER_KEYS = (
    "total_udhar_paise",
    "total_jama_paise",
    "cash_udhar_paise",
    "account_udhar_paise",
    "cash_jama_paise",
    "account_jama_paise",
    "other_udhar_paise",
    "other_jama_paise",
    "cash_waived_paise",
    "account_waived_paise",
    "other_waived_paise",
    "waived_paise",
)


async def refunds_owed(user: dict, f: dict, p5: bool) -> dict:
    """Refunds still to pay on cancelled bookings (refund payable − refunds paid, as the classic Cancelled report).
    Account-only: the Account + Other part of each refund's split; a refund with no split yet is counted, not valued."""
    day = f.get("as_of") or clock.today().isoformat()
    q = {"company_id": user["company_id"], "status": "Cancelled"}
    if f.get("projects"):
        q["project_id"] = {"$in": f["projects"]}
    if f.get("towers"):
        q["block_id"] = {"$in": f["towers"]}
    proj = {"_id": 0, "id": 1, "cancellation.at": 1, "cancellation.refund_paise": 1, "customer_name": 1}
    proj |= {"booking_number": 1, "flat_snapshot.flat_number": 1}
    bks = await db.bookings.find(q, proj).to_list(None)
    bks = [b for b in bks if (clock.day_of((b.get("cancellation") or {}).get("at")) or "9999") <= day]
    recs = defaultdict(list)
    async for r in db.refunds.find({"booking_id": {"$in": [b["id"] for b in bks]}}, {"_id": 0}):
        recs[r["booking_id"]].append(r)
    owed, n, unsplit, rows = 0, 0, 0, []
    for b in bks:
        rs = recs.get(b["id"], [])
        paid = [r for r in rs if r.get("status") == "Paid" and (r.get("paid_date") or "9999") <= day]
        if p5:  # REF1: the one refund rule
            left = refund_rule.state(b["cancellation"].get("refund_paise") or 0, rs, day)["owed"]
        else:
            split = next((r["split"] for r in rs if r.get("split")), None)
            if split is None:
                unsplit += 1 if b["cancellation"].get("refund_paise") else 0
                continue
            mine = sum(r.get("amount_paise") or 0 for r in paid if r.get("bucket") in ("Account", "Other"))
            left = max((split.get("Account") or 0) + (split.get("Other") or 0) - mine, 0)
        owed += left
        n += 1 if left else 0
        if left:
            flat = (b.get("flat_snapshot") or {}).get("flat_number") or ""
            rows.append(
                {
                    "booking_id": b["id"],
                    "k_flow": "refund",
                    "due": left,
                    "_sort": left,
                    "_d": {
                        "title": f"{b.get('customer_name') or '—'} · {flat}",
                        "sub": f"{b.get('booking_number')} · cancelled {clock.day_of(b['cancellation'].get('at'))}",
                        "link": f"/bookings/{b['id']}",
                        "figs": [["Refund owed", left, "neg"]],
                    },
                }
            )
    return {"paise": owed, "bookings": n, "unsplit": unsplit, "rows": rows}


def money_of(b: dict, p5: bool) -> dict:
    """One booking's money from its ledger summary. Account-only viewers get the Account share + other charges."""
    s = b.get("summary") or {}
    oc_total = sum((x.get("total_paise") or 0) for x in (b.get("other_charges") or []))
    other = s.get("other_jama_paise", 0)
    acct = s.get("account_jama_paise", 0) - s.get("account_waived_paise", 0)
    p5r = s.get("cash_jama_paise", 0) - s.get("cash_waived_paise", 0)
    if p5:
        billed, waived = s.get("total_udhar_paise", 0), s.get("waived_paise", 0)
        deal = (b.get("agreement_value_paise") or 0) + oc_total
        flat_recd = p5r + acct
    else:
        billed = s.get("account_udhar_paise", 0) + s.get("other_udhar_paise", 0)
        waived = s.get("account_waived_paise", 0) + s.get("other_waived_paise", 0)
        deal = s.get("account_order_raised_paise", 0) + oc_total
        flat_recd, p5r = acct, 0
    received = flat_recd + other
    keys = (
        ("cash_due_paise", "account_due_paise", "other_charges_due_paise")
        if p5
        else ("account_due_paise", "other_charges_due_paise")
    )
    due = sum(
        max(s.get(k, 0), 0) for k in keys
    )  # A1-e (owner): per share, gross — one share's advance never settles another's bill
    adv = sum(max(-s.get(k, 0), 0) for k in keys)
    return {
        "deal": deal,
        "billed": billed,
        "received": received,
        "flat_received": flat_recd,
        "other_received": other,
        "p5": p5r,
        "account": acct,
        "waived": waived,
        "due": due,
        "advance": adv,
        "net": due - adv,
        "notbilled": max(deal - billed, 0),
    }


MONEY_KEYS = [
    "deal",
    "billed",
    "received",
    "flat_received",
    "other_received",
    "p5",
    "account",
    "waived",
    "due",
    "advance",
    "net",
    "notbilled",
    "loan",
    "n",
]


def add(into: dict, m: dict) -> None:
    for k in MONEY_KEYS:
        into[k] = into.get(k, 0) + m.get(k, 0)


async def home_loans(bids: list[str], day: str | None = None) -> dict:
    out = defaultdict(int)
    q = {"booking_id": {"$in": bids}, "status": D.CLEARED, "payment_mode_code": "LOAN_DISBURSEMENT"}
    async for p in db.payments.find(
        q | ({"payment_date": {"$lte": day}} if day else {}),
        {"_id": 0, "booking_id": 1, "amount_paise": 1},
    ):
        out[p["booking_id"]] += p["amount_paise"]
    return out


def as_of_label() -> str:
    return clock.today().isoformat()


_ROWS = Memo(300000)  # A1-e: per-booking contribution rows, reused only under the marker they were computed at


async def per_booking(kind: str, rows: list[dict], key: tuple, compute) -> dict:
    """{booking_id: value}: each booking's FIN contribution, recomputed only for bookings whose marker (ledger_rev,
    money_rev, version, updated_at — read in the same document as the row) moved since. `key` carries the rest the
    value depends on (day, P5 rule, masters stamp). The marker lives in the database, so every copy agrees; a value is
    always computed from data read after its marker, so it is never older than the marker it is stored under."""
    out, miss = {}, []
    for r in rows:
        hit = _ROWS.get((kind, r["id"], key), mark(r))
        if hit is None:
            miss.append(r)
        else:
            out[r["id"]] = hit
    STATS[kind] = STATS.get(kind, 0) + len(miss)
    c = RECOMPUTED.get()
    if c is not None:
        c[0] += len(miss)
        c[1] += len(rows)
    if miss:
        got = await compute(miss)
        for r in miss:
            _ROWS.put((kind, r["id"], key), mark(r), got[r["id"]])
            out[r["id"]] = got[r["id"]]
    return out


RECOMPUTED: contextvars.ContextVar = contextvars.ContextVar("pw_recomputed", default=None)  # [recomputed, rows]
STATS: dict = {}  # bookings recomputed per kind, since start (lab / profile evidence)


async def masters_stamp(cid: str) -> str:
    from routers.catalogues import catalogue_stamp

    return await catalogue_stamp(cid)
