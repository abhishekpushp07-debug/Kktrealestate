"""Gap-free internal receipt numbers (REQ-28/38, REQ-483/487). The payment insert itself takes the number: the
unique index (company, series, seq) on payments makes the row the allocation, so a refused or failed post never
consumes one, in standalone and transaction mode alike. `counters` stays the never-reset high-water mark (a reseed
that wipes payments carries on from it); it only moves forward, after a committed insert ($max)."""

from pymongo import ASCENDING, DESCENDING
from pymongo.errors import DuplicateKeyError

from db import db
from services.numbering import _fmt, financial_year

SCOPE = "receipt_number"
_ready = {"ix": False}


async def ensure_index():
    if not _ready["ix"]:
        await db.payments.create_index(
            [("company_id", ASCENDING), ("receipt_series", ASCENDING), ("receipt_seq", ASCENDING)],
            unique=True,
            name="receipt_series_seq",
            partialFilterExpression={"receipt_seq": {"$exists": True}},
        )
        _ready["ix"] = True


async def _next(company_id: str, fy: str) -> int:
    c = await db.counters.find_one({"scope": SCOPE, "key": fy}, {"seq": 1})
    last = await db.payments.find_one(
        {"company_id": company_id, "receipt_series": fy, "receipt_seq": {"$exists": True}},
        {"receipt_seq": 1},
        sort=[("receipt_seq", DESCENDING)],
    )
    return max((c or {}).get("seq", 0), (last or {}).get("receipt_seq", 0)) + 1


async def insert_numbered(p: dict, company: dict, day, pad: int = 5) -> dict:
    """Insert the payment with the next receipt number of its FY. A concurrent winner of the same number → next one."""
    await ensure_index()
    fy = financial_year(day, company.get("financial_year_start_month") or 4)
    for _ in range(200):
        seq = await _next(p["company_id"], fy)
        p.update(receipt_series=fy, receipt_seq=seq, receipt_number=_fmt("receipt", company, fy, seq, pad))
        try:
            await db.payments.insert_one(p)
            break
        except DuplicateKeyError as e:
            if not {"receipt_seq", "receipt_number"} & set((e.details or {}).get("keyPattern") or {}):
                raise  # another unique rule (id, idempotency key): not a number race
            p.pop("_id", None)
    else:
        raise RuntimeError("receipt series: could not allocate after 200 tries")
    await db.counters.update_one({"scope": SCOPE, "key": fy}, {"$max": {"seq": seq}}, upsert=True)
    return p


async def skipped(db_=None) -> set[str]:
    """Numbers recorded in the audited skipped-numbers register (issued before the fix; never renumbered)."""
    return {s["number"] async for s in (db_ or db).number_skips.find({}, {"number": 1})}
