"""3J REQ-440: the three totals on every booking-level report row (and a scope line where rows are not bookings)."""

from db import db
from services.price_model import three_totals

KEYS = ("total_deal_value", "total_agreement_value", "total_p5")
COLS = [
    {"key": "total_deal_value", "label": "Total deal value", "type": "money", "default": True, "width": 13},
    {"key": "total_agreement_value", "label": "Total agreement value", "type": "money", "default": True, "width": 13},
    {"key": "total_p5", "label": "Total P5 mode", "type": "money", "default": True, "width": 12},
]
PROJ = {
    "_id": 0,
    "id": 1,
    "pricing.model": 1,
    "pricing.price.total_deal_value": 1,
    "pricing.price.total_agreement_value": 1,
    "pricing.price.total_p5": 1,
    "pricing.total_final_value_paise": 1,
    "cash_agreed_paise": 1,
    "account_agreed_paise": 1,
    "agreement_value_paise": 1,
    "other_charges.code": 1,
    "other_charges.total_paise": 1,
    "block_name": 1,
    "status": 1,
}


def attach(spec: dict, mode: str = "rows") -> dict:
    """Register the three totals on a report spec: per-row columns, or one scope line (mode="line")."""
    spec["three_totals"] = mode
    if mode == "rows":
        spec["columns"] = spec["columns"] + COLS
        spec["totals"] = list(spec["totals"]) + list(KEYS)
    return spec


def of(b: dict) -> dict:
    t = three_totals(b)
    return {
        "total_deal_value": t["total_deal_value_paise"],
        "total_agreement_value": t["total_agreement_value_paise"],
        "total_p5": t["total_p5_paise"],
    }


async def enrich(rows: list[dict]) -> None:
    ids = list({r["booking_id"] for r in rows if r.get("booking_id") and KEYS[0] not in r})
    if not ids:
        return
    by = {b["id"]: of(b) for b in await db.bookings.find({"id": {"$in": ids}}, PROJ).to_list(None)}
    for r in rows:
        if KEYS[0] not in r:
            r.update(by.get(r.get("booking_id")) or dict.fromkeys(KEYS, 0))


async def scope_line(company_id: str, rows: list[dict]) -> dict:
    """Σ three totals over the live bookings of the towers in view (rows that are stages, not bookings)."""
    blocks = sorted({r["block"].strip() for r in rows if (r.get("block") or "").strip()})
    q = {"company_id": company_id, "deleted_at": None, "status": {"$in": ["Active", "Completed"]}}
    if blocks:
        q["block_name"] = {"$in": blocks}
    t = dict.fromkeys(KEYS, 0)
    for b in await db.bookings.find(q, PROJ).to_list(None):
        for k, v in of(b).items():
            t[k] += v
    from services.pdf import inr

    return {
        "key": "three_totals",
        "text": f"Live bookings in view — Total deal value {inr(t['total_deal_value'])} · Total agreement value "
        f"{inr(t['total_agreement_value'])} · Total P5 mode {inr(t['total_p5'])}",
        "link": None,
        "tone": None,
        "totals": t,
    }
