"""MC1c (REQ-1007): every number series is per company. The old single-field unique indexes become unique on
(number…, company_id) — the same rule inside one company, lookups by the number alone still use the index. The new
index is built first; the old one is dropped only once the new one exists. KKT's counters are the same documents, so
its next number in every series is exactly what it would have been (Q-192). Idempotent; never fatal at start-up."""

import logging

from pymongo import ASCENDING
from pymongo.errors import OperationFailure

from core import company_scope as cs
from db import db

log = logging.getLogger("kkt.series")
S = {"$type": "string"}
# (collection, old unique index, keys, partialFilterExpression)
SERIES = [
    ("bookings", "booking_number_1", ["booking_number"], None),
    ("payments", "receipt_number_1", ["receipt_number"], None),
    ("customers", "customer_code_1", ["customer_code"], None),
    ("demands", "uniq_demand_number", ["demand_number"], None),
    ("counters", "scope_1_key_1", ["scope", "key"], None),
    ("leads", "uniq_lead_number", ["lead_number"], {"lead_number": S}),
    ("site_visits", "uniq_visit_number", ["visit_number"], {"visit_number": S}),
    ("service_requests", "uniq_ticket_number", ["ticket_number"], {"ticket_number": S}),
    ("waivers", "uniq_waiver_number", ["waiver_number"], {"waiver_number": S}),
    ("waivers", "uniq_cn_number", ["cn_number"], {"cn_number": S}),
    ("refunds", "uniq_refund_number_bucket", ["refund_number", "bucket"], None),
    ("doc_verifications", "uniq_doc_verification_code", ["code"], {"code": S}),
    ("number_skips", "number_1", ["number"], None),
    ("construction_stages", "name_1", ["name"], None),  # decision 2026-11-30: stage names per company
    ("settings", "key_1", ["key"], None),  # company setting keys per company; platform keys keep company_id absent
    ("cache", "key_1", ["key"], None),  # MC1d: the shared Mongo cache (when Redis is off) is per company too
]


def new_name(old: str) -> str:
    return f"co_{old}"


def spec(keys: list[str]) -> list:
    return [(k, ASCENDING) for k in keys] + [("company_id", ASCENDING)]


async def ensure_one(coll: str, old: str, keys: list[str], pfe: dict | None) -> str:
    c = db[coll]
    info = await c.index_information()
    name = new_name(old)
    if name not in info:
        try:
            await c.create_index(
                spec(keys), unique=True, name=name, **({"partialFilterExpression": pfe} if pfe else {})
            )
        except OperationFailure as e:
            log.warning("series index %s.%s not built (old one kept): %s", coll, name, str(e)[:160])
            return "new index failed — old kept"
        info = await c.index_information()
    if name in info and old in info:
        try:
            await c.drop_index(old)
        except OperationFailure:
            pass  # another replica dropped it first
        return "replaced"
    return "ok"


async def ensure() -> dict:
    """Start-up (and the ensure_indexes helper): build new, then drop old, per series."""
    out = {}
    with cs.platform("per-company series indexes"):
        for coll, old, keys, pfe in SERIES:
            out[f"{coll}.{new_name(old)}"] = await ensure_one(coll, old, keys, pfe)
        out["sweep"] = await ensure_sweep()
    return out


async def ensure_sweep() -> int:
    """MC1d: the lock's safety sweep probes {company_id: None} on every locked collection — one whose indexes do not
    start with company_id gets a plain company_id index, so the probe is an index lookup, not a scan."""
    n = 0
    existing = set(await db.list_collection_names())
    for coll in sorted(cs.SCOPED & existing):
        info = await db[coll].index_information()
        if not any(v["key"][0][0] == "company_id" for v in info.values()):
            await db[coll].create_index([("company_id", ASCENDING)], name="co_sweep")
            n += 1
    return n
