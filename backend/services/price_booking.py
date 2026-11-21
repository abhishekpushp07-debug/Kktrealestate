"""Phase 3J-C — a 3J price → the booking's other-charge lines (REQ-410/411).

Plan instalments split Cash / Account on the existing buckets (cash = Cash component, account = In account; parking is
inside the split). GST on account is one line demanded with the stages in proportion; maintenance and each other cost
are their own Account-side lines at their billing time, each with its own GST."""

from db import db
from services import breakdown as BD


def _paise(r: int) -> int:
    return int(r) * 100


async def charge_lines(price: dict, company_id: str, has_plan: bool) -> list[dict]:
    maint_ct = await db.charge_types.find_one({"company_id": company_id, "code": "MAINT"}, {"_id": 0})
    lines = []
    m = price["maintenance"]
    if m["value"]:
        ln = BD._line(
            "Maintenance",
            "MAINT",
            _paise(m["value"]),
            price["maintenance_gst"]["percent"],
            (maint_ct or {}).get("default_demand_timing") or "on_possession",
            head_id=(maint_ct or {}).get("id"),
            calc=m.get("mode") or "fixed",
            base=f"₹{m['rate']:g}/sq ft × {price['area']:g} sq ft" if m.get("mode") == "per_sqft" else None,
            source="maintenance",
        )
        lines.append(
            ln
            | {
                "gst_paise": _paise(price["maintenance_gst"]["amount"]),
                "total_paise": _paise(m["value"] + price["maintenance_gst"]["amount"]),
            }
        )
    for o in price["others"]:
        if not o["amount"]:
            continue
        ln = BD._line(
            o["name"],
            o["code"],
            _paise(o["amount"]),
            o["gst_percent"],
            o.get("demand_at") or "on_booking",
            head_id=o.get("charge_type_id"),
            calc=o.get("mode") or "fixed",
            base=f"₹{o['rate']:g}/sq ft × {price['area']:g} sq ft" if o.get("mode") == "per_sqft" else None,
        )
        lines.append(ln | {"gst_paise": _paise(o["gst"]), "total_paise": _paise(o["amount"] + o["gst"])})
    g = price["gst_account"]
    if g["amount"]:
        agr = BD.agreement_gst_line(_paise(price["account"]), g["percent"], has_plan)
        agr |= {
            "name": f"GST on account ({g['percent']:g}%)",
            "base": f"{g['percent']:g}% of In account",
            "gst_paise": _paise(g["amount"]),
            "total_paise": _paise(g["amount"]),
        }
        lines.append(agr)
    return lines
