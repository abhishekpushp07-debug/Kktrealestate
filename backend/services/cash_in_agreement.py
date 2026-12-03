"""MC4-c (REQ-1064…1068, Q-210): "Include cash component in agreement value?" — Standard English companies only.
Include: this booking's agreement value = Account + Cash (its agreement figure, GST base and 10 % cap follow);
Ignore / closed / pop-up off: Account only, as KKT works today. The choice is stored on the booking."""

from db import db
from services import wording
from utils import write_audit

LABEL = {"included": "Included", "not_included": "Not included"}


def choice_for(cid: str, asked: str | None) -> str | None:
    """The price-card flag to price with: None for KKT (no money change), else include / ignore (default Ignore)."""
    if not wording.is_standard(cid):
        return None
    return "include" if asked == "include" else "ignore"


def stored(cid: str, price: dict) -> dict:
    if not wording.is_standard(cid):
        return {}
    return {"cash_in_agreement": "included" if price.get("cash_in_agreement") == "include" else "not_included"}


async def audit(user: dict, doc: dict, ip: str | None) -> None:
    if "cash_in_agreement" not in doc:
        return
    from services.billing_rule import cap_base

    await write_audit(user, "booking.cash_in_agreement", "booking", doc["id"],
                      after={"cash_in_agreement": LABEL[doc["cash_in_agreement"]],
                             "agreement_value_paise": cap_base(doc)}, ip=ip)  # fmt: skip


async def audit_followed(user: dict, before: dict, after: dict, reason: str, ip: str | None) -> None:
    """MC4: an Included booking's agreement value follows Account + the current Cash when Cash is edited later."""
    if before.get("cash_in_agreement") != "included" or before["cash_agreed_paise"] == after["cash_agreed_paise"]:
        return
    from services.billing_rule import cap_base

    await write_audit(user, "booking.cash_in_agreement_followed", "booking", after["id"],
                      before={"cash_agreed_paise": before["cash_agreed_paise"], "agreement_value_paise": cap_base(before)},
                      after={"cash_agreed_paise": after["cash_agreed_paise"], "agreement_value_paise": cap_base(after),
                             "cash_in_agreement": "Included", "reason": reason}, ip=ip)  # fmt: skip


async def popup_on(cid: str) -> bool:
    if not wording.is_standard(cid):
        return False
    co = await db.companies.find_one({"id": cid}, {"_id": 0, "booking_settings": 1}) or {}
    return (co.get("booking_settings") or {}).get("cash_popup", True) is not False


async def set_popup(user: dict, on: bool, ip: str | None) -> dict:
    cid = user["company_id"]
    before = await popup_on(cid)
    await db.companies.update_one({"id": cid}, {"$set": {"booking_settings.cash_popup": on}})
    if before != on:
        await write_audit(user, "company.cash_popup_default" if not on else "company.cash_popup_on", "company", cid,
                          before={"cash_popup": "On" if before else "Off"},
                          after={"cash_popup": "On" if on else "Off"}, ip=ip)  # fmt: skip
    return {"applies": True, "cash_popup": on}


def disagreement(b: dict) -> dict | None:
    """Q-210: what of agreement value / GST base / cap base disagrees with the booking's stored choice (None = all agree)."""
    if "cash_in_agreement" not in b:
        return None
    from services import billing_rule as BR
    from services.agreement import _gst_total
    from services.price_model import gst_of, three_totals

    A, P = b["account_agreed_paise"], b["cash_agreed_paise"]
    want = A + P if b["cash_in_agreement"] == "included" else A
    price = (b.get("pricing") or {}).get("price") or {}
    ga = price.get("gst_account") or {}
    got = {
        "agreement_value": three_totals(b)["total_agreement_value_paise"] - price.get("total_gst", 0) * 100,
        "agreement_card": BR.cap_base(b) + _gst_total(b) - price.get("total_gst", 0) * 100,
        "gst_base_gst": ga.get("amount", 0) * 100,
        "cap_base": BR.cap_base(b),
    }
    exp = {"agreement_value": want, "agreement_card": want, "gst_base_gst": gst_of(want // 100, ga.get("percent", 0)) * 100,
           "cap_base": want}  # fmt: skip
    bad = {k: {"got": got[k], "want": exp[k]} for k in exp if got[k] != exp[k]}
    return bad or None
