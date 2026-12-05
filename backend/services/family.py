"""R0 REQ-474/475: Family (related-party) membership — own collection with add / remove history.
`is_family` is THE helper every report uses (current membership)."""

from db import db


async def family_ids(company_id: str) -> set[str]:
    return {
        m["customer_id"]
        async for m in db.family_members.find({"company_id": company_id, "active": True}, {"customer_id": 1})
    }


async def is_family(obj: dict) -> bool:
    """obj = a booking (has customer_id) or a customer (has id) — current membership."""
    cid = obj.get("customer_id") or obj.get("id")
    return bool(cid and await db.family_members.find_one({"customer_id": cid, "active": True}, {"_id": 1}))
