"""phase-bk2 (REQ-1123…1132): gap-free demand, credit-note and site-visit numbers, the phase-bk booking pattern.
The saved row is the allocation: the number is written by the guarded write itself, as its last step, and the
existing unique index (number, company) refuses a number someone else saved meanwhile → the next one. A refused write
(lost race, already decided, full slot) saves no number, so none is used up. `counters` stays the high-water mark and
only moves forward after the save ($max); the next number is counter + 1, stepping over any already saved one."""

import asyncio
from collections import defaultdict

from pymongo.errors import DuplicateKeyError

from db import db
from services.numbering import _fmt, financial_year

TRIES = 200
_LOCKS: dict[str, asyncio.Lock] = defaultdict(asyncio.Lock)


class Series:
    def __init__(self, kind: str, coll: str, field: str, pad: int = 4, default_format: str | None = None):
        self.kind, self.coll, self.field, self.pad, self.default_format = kind, coll, field, pad, default_format
        self.scope = f"{kind}_number"

    def fy(self, company: dict, day) -> str:
        return financial_year(day, company.get("financial_year_start_month") or 4)

    def number(self, company: dict, fy: str, seq: int) -> str:
        if self.default_format:
            fmt = company.get(f"{self.kind}_number_format") or self.default_format
            company = {**company, f"{self.kind}_number_format": fmt}
        return _fmt(self.kind, company, fy, seq, self.pad)

    async def next(self, company: dict, fy: str, after: int = 0, walk: bool = False) -> int:
        """Counter + 1 (one read). After a clash (`walk`), step over every number already saved."""
        c = await db.counters.find_one({"scope": self.scope, "key": fy}, {"seq": 1})
        seq = max((c or {}).get("seq", 0), after) + 1
        while walk and await db[self.coll].find_one(
            {"company_id": company["id"], self.field: self.number(company, fy, seq)}, {"_id": 1}
        ):
            seq += 1
        return seq

    def _clash(self, e: DuplicateKeyError) -> bool:
        return self.field in set((e.details or {}).get("keyPattern") or {})

    async def _write(self, company: dict, fy: str, write, after: int = 0, commit: bool = True) -> int | None:
        """write(number) → True saved / False refused by its guard. Returns the seq saved, or None (nothing used).
        Saves of one company queue for the number inside this process (one short write each, no retry storm under a
        burst); a clash with another server process is the unique index's DuplicateKeyError → the next number."""
        async with _LOCKS[f"{self.scope}:{company['id']}"]:
            seq = await self.next(company, fy, after)
            for _ in range(TRIES):
                try:
                    if not await write(self.number(company, fy, seq)):
                        return None
                    if commit:  # still inside the queue: the next save reads an up-to-date counter
                        await self.commit(fy, seq)
                    return seq
                except DuplicateKeyError as e:
                    if not self._clash(e):
                        raise  # another unique rule (e.g. one demand per instalment): the caller's refusal
                    seq = await self.next(company, fy, seq, walk=True)
        raise RuntimeError(f"{self.scope}: could not allocate after {TRIES} tries")

    async def commit(self, fy: str, seq: int):
        await db.counters.update_one({"scope": self.scope, "key": fy}, {"$max": {"seq": seq}}, upsert=True)

    async def insert(self, doc: dict, company: dict, day, after: int = 0, commit: bool = True) -> int:
        """Insert `doc` with the next number. Another unique rule's DuplicateKeyError reaches the caller unnumbered."""
        fy = self.fy(company, day)

        async def write(num):
            doc[self.field] = num
            doc.pop("_id", None)
            try:
                await db[self.coll].insert_one(doc)
            except DuplicateKeyError:
                doc.pop(self.field, None)
                raise
            return True

        return await self._write(company, fy, write, after, commit)

    async def set_on(self, filt: dict, update: dict, company: dict, day) -> str | None:
        """Guarded update: `filt` must still match (else None, no number used); `update["$set"]` gets the number."""
        fy = self.fy(company, day)
        saved = {}

        async def write(num):
            u = {**update, "$set": {**update.get("$set", {}), self.field: num}}
            if not (await db[self.coll].update_one(filt, u)).modified_count:
                return False
            saved["n"] = num
            return True

        return saved["n"] if await self._write(company, fy, write) is not None else None

    async def assign(self, filt: dict, company: dict, day) -> str | None:
        """For a row whose guard has already passed (e.g. a claimed visit slot): reserve the next number atomically
        (works across server processes) and write it on the row. A counter behind saved numbers → walk, as above."""
        fy = self.fy(company, day)
        c = await db.counters.find_one_and_update(
            {"scope": self.scope, "key": fy}, {"$inc": {"seq": 1}}, upsert=True, return_document=True
        )
        num = self.number(company, fy, c["seq"])
        try:
            if (await db[self.coll].update_one(filt, {"$set": {self.field: num}})).modified_count:
                return num
            return None
        except DuplicateKeyError as e:
            if not self._clash(e):
                raise
            return await self.set_on(filt, {}, company, day)


DEMAND = Series("demand", "demands", "demand_number")
CREDIT_NOTE = Series("credit_note", "waivers", "cn_number")
VISIT = Series("visit", "site_visits", "visit_number", default_format="SV-{FY}-{SEQ}")
CUSTOMER = Series("customer", "customers", "customer_code")  # BK3: the last 5 series
LEAD = Series("lead", "leads", "lead_number")
REFUND = Series("refund", "refunds", "refund_number")
WAIVER = Series("waiver", "waivers", "waiver_number")
SERVICE_REQUEST = Series("service_request", "service_requests", "ticket_number", default_format="SR-{FY}-{SEQ}")
