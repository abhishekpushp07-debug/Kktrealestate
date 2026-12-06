"""Phase 3J v2 REQ-410 — a v2 price → the booking's charge lines.

Everything goes through the payment plan: P5 mode bills = plan % × P5 (cash bucket, no GST); Account bills = plan % ×
Account (account bucket) plus one "GST" line carrying every GST that is on (account + optional), demanded with the
stages in the same proportion. No separate parking / maintenance / other-cost lines for new-model bookings."""

from services import breakdown as BD


def charge_lines(price: dict, has_plan: bool) -> list[dict]:
    g = price["total_gst"]
    if not g:
        return []
    ga = price["gst_account"]
    parts = [f"{ga['percent']:g}% on account"]
    for k, label in (("gst_parking", "parking"), ("gst_maintenance", "maintenance")):
        if price[k]["on"]:
            parts.append(f"{price[k]['percent']:g}% on {label}")
    parts += [f"{o['gst']['percent']:g}% on {o.get('name') or 'other cost'}" for o in price["others"] if o["gst"]["on"]]
    if price.get("cash_in_agreement") == "include":  # MC4: GST base = Account + Cash
        parts[0] = f"{ga['percent']:g}% on account + cash"
    ln = BD.agreement_gst_line(price.get("agreement_base", price["account"]) * 100, ga["percent"] or 1, has_plan)
    return [
        ln
        | {
            "name": "GST",
            "gst_percent": ga["percent"],
            "base": " + ".join(parts),
            "gst_paise": g * 100,
            "total_paise": g * 100,
        }
    ]
