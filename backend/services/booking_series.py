"""phase-bk (REQ-1079…1083): gap-free booking numbers. The booking insert itself takes the number, as the last write of
the booking's unit of work, after the flat claim: a refused (409) or failed save never uses one up.
- A unique index (company, booking_number) makes the row the allocation; the next number is the company's counter + 1,
  stepping over any number already saved (a counter that lagged behind a crash).
- Standalone (no transactions): a concurrent winner of the same number → DuplicateKeyError → the next one.
- Transaction mode: a clash with another open booking is a write conflict, so the whole booking is retried by
  `@transactional`; a clash with a committed one is relabelled transient and retried the same way.
- `counters` stays the high-water mark; it only moves forward, after the save is certain ($max)."""

import asyncio
from collections import defaultdict
from contextlib import nullcontext

from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError

from db import db
from services.numbering import _fmt, financial_year

SCOPE = "booking_number"
PAD = 4
_ready = {"ix": False}
_LOCKS: dict[str, asyncio.Lock] = defaultdict(asyncio.Lock)


def serial(company_id: str):
    """Transaction mode: one booking save per company at a time inside this process, so concurrent saves queue for
    the next number instead of aborting each other's transactions (another instance's clash is still retried)."""
    from uow import STATE

    return _LOCKS[company_id] if STATE["transactions"] else nullcontext()


async def ensure_index():
    """Outside any transaction (an index build cannot run inside one). Existing numbers are already unique."""
    if not _ready["ix"]:
        await db.bookings.create_index(
            [("company_id", ASCENDING), ("booking_number", ASCENDING)],
            unique=True,
            name="booking_number_unique",
            partialFilterExpression={"booking_number": {"$type": "string"}},
        )
        _ready["ix"] = True


def _number(company: dict, fy: str, seq: int) -> str:
    return _fmt("booking", company, fy, seq, PAD)


async def _next(company: dict, fy: str, kw: dict) -> int:
    c = await db.counters.find_one({"scope": SCOPE, "key": fy}, {"seq": 1}, **kw)
    seq = (c or {}).get("seq", 0) + 1
    while await db.bookings.find_one(
        {"company_id": company["id"], "booking_number": _number(company, fy, seq)}, {"_id": 1}, **kw
    ):
        seq += 1  # fmt: skip
    return seq


async def insert_numbered(doc: dict, company: dict, day, uow) -> int:
    """Insert the booking with the next number of its company and FY; returns the seq (for `commit`)."""
    fy = financial_year(day, company.get("financial_year_start_month") or 4)
    kw = uow.kw()
    for _ in range(200):
        seq = await _next(company, fy, kw)
        doc["booking_number"] = _number(company, fy, seq)
        try:
            await db.bookings.insert_one(doc, **kw)
            return seq
        except DuplicateKeyError as e:
            if "booking_number" not in set((e.details or {}).get("keyPattern") or {}):
                raise  # another unique rule (id): not a number race
            if kw:
                e._add_error_label("TransientTransactionError")  # the transaction is aborted: retry the whole booking
                raise
            doc.pop("_id", None)
    raise RuntimeError("booking series: could not allocate after 200 tries")


async def commit(day, company: dict, seq: int):
    """After the unit of work committed: the counter catches up (never moves back)."""
    fy = financial_year(day, company.get("financial_year_start_month") or 4)
    await db.counters.update_one({"scope": SCOPE, "key": fy}, {"$max": {"seq": seq}}, upsert=True)
