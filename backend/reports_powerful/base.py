"""Phase A1: Powerful reports · Financials. Money truth is the ledger's own booking summary (the same lines the classic
project-statement and the ledger tie-out read) plus services.definitions — no new money maths, only sums of those fields."""

from collections import defaultdict

from db import db
from services import clock
from services import definitions as D
from services.family import family_ids

P5_PERM = "reports.cash_vs_account.view"  # REQ-748: without it every figure is the Account share only
FLOOR_BANDS = [("Ground–4", 0, 4), ("5–9", 5, 9), ("10–14", 10, 14), ("15+", 15, 999)]
FILTER_KEYS = ["projects", "towers", "flat_types", "floor_bands", "facing", "customer_type", "sales", "statuses"]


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
        },
    ).to_list(None)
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
    ts = D.two_sided(billed, received, waived)
    bal = ts["balance_signed_paise"]
    return {
        "deal": deal,
        "billed": billed,
        "received": received,
        "flat_received": flat_recd,
        "other_received": other,
        "p5": p5r,
        "account": acct,
        "waived": waived,
        "due": max(-bal, 0),
        "advance": max(bal, 0),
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
    "notbilled",
    "loan",
    "n",
]


def add(into: dict, m: dict) -> None:
    for k in MONEY_KEYS:
        into[k] = into.get(k, 0) + m.get(k, 0)


async def home_loans(bids: list[str]) -> dict:
    out = defaultdict(int)
    async for p in db.payments.find(
        {"booking_id": {"$in": bids}, "status": D.CLEARED, "payment_mode_code": "LOAN_DISBURSEMENT"},
        {"_id": 0, "booking_id": 1, "amount_paise": 1},
    ):
        out[p["booking_id"]] += p["amount_paise"]
    return out


def as_of_label() -> str:
    return clock.today().isoformat()
