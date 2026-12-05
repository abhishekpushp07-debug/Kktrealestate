"""Phase 3J v2 — the flat-cost / booking-price money model (REQ-386…443). Whole rupees; per sq ft = × saleable area.

Total (before GST) = Flat after discount + Parking + Maintenance + Other costs = P5 mode + Account.
GST on account auto 1 % if Account ≤ ₹45,00,000 else 5 %; optional GST on parking / maintenance / each other cost
(off unless switched on; 18 % when on). Total agreement value = Account + all GST that is on; Total P5 mode = P5 mode;
Total deal value = P5 + agreement."""

from decimal import ROUND_HALF_UP, Decimal

from utils import ApiError

GST_THRESHOLD = 45_00_000
OPTIONAL_GST = 18.0


def rnd(x) -> int:
    return int(Decimal(str(x)).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def gst_of(amount: int, rate: float) -> int:
    return rnd(Decimal(amount) * Decimal(str(rate)) / 100)


def auto_account_rate(account: int) -> float:
    return 1.0 if account <= GST_THRESHOLD else 5.0


def round_rule(v: int, rule: str | None) -> int:
    if rule == "nearest_100":
        return rnd(Decimal(v) / 100) * 100
    if rule == "nearest_1000":
        return rnd(Decimal(v) / 1000) * 1000
    return v


def line_amount(line: dict | None, area: float) -> int:
    """A cost line {mode, rate, amount}: per sq ft → rate × area (to the rupee); fixed → the typed ₹ amount."""
    if not line:
        return 0
    if line.get("mode") == "per_sqft":
        if line.get("rate") is None:
            return 0
        if not area:
            raise ApiError(422, "Add the saleable area first", "AREA_MISSING")
        return rnd(Decimal(str(line["rate"])) * Decimal(str(area)))
    return int(line.get("amount") or 0)


def cost_totals(cost: dict, area: float, rounding: str | None = None) -> dict:
    fl = cost.get("flat") or {}
    flat = line_amount(fl, area)
    if fl.get("mode") == "per_sqft":
        flat = round_rule(flat, rounding)
    parking = line_amount(cost.get("parking"), area)
    maint = line_amount(cost.get("maintenance"), area)
    others = [line_amount(o, area) for o in cost.get("others") or []]
    return {
        "flat": flat,
        "parking": parking,
        "maintenance": maint,
        "others": others,
        "others_total": sum(others),
        "total": flat + parking + maint + sum(others),
    }


def cost_fields(cost: dict, area: float, rounding: str | None, user_id: str | None, now: str) -> dict:
    """The flat fields a saved 3J cost record sets — price_paise always comes from the record itself."""
    t = cost_totals(cost, area, rounding)
    return {
        "cost": {**cost, "saved_at": now, "saved_by": user_id},
        "cost_ready": bool(area and t["flat"] > 0),
        "price_paise": t["flat"] * 100,
        "pricing_status": "ready" if area and t["flat"] > 0 else "pending",
        "cost_summary_paise": {k: (v * 100 if isinstance(v, int) else v) for k, v in t.items() if k != "others"},
        "updated_at": now,
    }


def is_ready(area: float | None, cost: dict | None, rounding: str | None = None) -> bool:
    if not area or not cost:
        return False
    try:
        return cost_totals(cost, area, rounding)["flat"] > 0
    except ApiError:
        return False


def _check_rate(v) -> float:
    v = float(v)
    if not 0 <= v <= 28:
        raise ApiError(422, "GST rate must be between 0 % and 28 %", "VALIDATION_ERROR")
    return v


def _optional(sw: dict | None, preset: dict | None, amount: int) -> dict:
    """An optional GST switch: the booking's choice, else the Masters preset, else off. On → 18 % unless set."""
    sw = (
        sw
        if sw is not None
        else {"on": bool((preset or {}).get("gst_on")), "percent": (preset or {}).get("gst_percent")}
    )
    on = bool(sw.get("on"))
    pct = sw.get("percent")
    rate, src = (_check_rate(pct), "set") if pct is not None and float(pct) != OPTIONAL_GST else (OPTIONAL_GST, "auto")
    return {"on": on, "percent": rate, "source": src, "amount": gst_of(amount, rate) if on else 0}


def _discount(inp: dict, area: float, flat_value: int) -> int:
    if inp.get("discount_mode") == "per_sqft":
        d = rnd(Decimal(str(inp.get("discount_rate") or 0)) * Decimal(str(area)))
    else:
        d = int(inp.get("discount_total") or 0)
    if d < 0 or d > flat_value:
        raise ApiError(422, "The discount can't be more than the flat value", "DISCOUNT_TOO_HIGH")
    return d


def _split(inp: dict, total: int) -> tuple[int, int]:
    p5 = inp.get("p5")
    if p5 is None:
        raise ApiError(422, "Type the P5 mode amount (0 is allowed)", "P5_MISSING")
    p5 = int(p5)
    account = total - p5
    if inp.get("account") is not None and int(inp["account"]) != account:
        raise ApiError(422, "P5 mode + Account must add up to Total (before GST)", "SPLIT_MISMATCH")
    if p5 < 0 or account < 0:
        raise ApiError(422, "P5 mode can't be more than Total (before GST)", "SPLIT_MISMATCH")
    if account == 0:
        raise ApiError(422, "Account can't be ₹0 — the agreement needs a value", "ACCOUNT_ZERO")
    return p5, account


def compute(cost: dict, area: float, inp: dict, rounding: str | None = None) -> dict:
    """Every figure of the price card from the flat's saved cost + the editable inputs (discount, split, GST)."""
    t = cost_totals(cost, area, rounding)
    disc = _discount(inp, area, t["flat"])
    fad = t["flat"] - disc
    total = fad + t["parking"] + t["maintenance"] + t["others_total"]
    p5, account = _split(inp, total)
    inc = inp.get("cash_in_agreement") == "include" and p5 > 0  # MC4 REQ-1065: agreement value = Account + Cash
    base = account + p5 if inc else account
    ga = inp.get("gst_account_percent")
    acc_rate, acc_src = (_check_rate(ga), "set") if ga is not None else (auto_account_rate(base), "auto")
    g_acc = gst_of(base, acc_rate)
    g_park = _optional(inp.get("gst_parking"), cost.get("parking"), t["parking"])
    g_maint = _optional(inp.get("gst_maintenance"), cost.get("maintenance"), t["maintenance"])
    sw_o = inp.get("gst_others") or []
    others = []
    for i, o in enumerate(cost.get("others") or []):
        g = _optional(sw_o[i] if i < len(sw_o) else None, o, t["others"][i])
        others.append({**o, "amount": t["others"][i], "gst": g})
    total_gst = g_acc + g_park["amount"] + g_maint["amount"] + sum(o["gst"]["amount"] for o in others)
    agreement = base + total_gst
    out = {
        "model": "3j-v2",
        "area": area,
        "flat": {**(cost.get("flat") or {}), "value": t["flat"]},
        "discount": {"mode": inp.get("discount_mode") or "total", "rate": inp.get("discount_rate"), "amount": disc},
        "flat_after_discount": fad,
        "parking": {**(cost.get("parking") or {}), "value": t["parking"]},
        "maintenance": {**(cost.get("maintenance") or {}), "value": t["maintenance"]},
        "others": others,
        "others_total": t["others_total"],
        "total_before_gst": total,
        "p5": p5,
        "account": account,
        "gst_account": {"percent": acc_rate, "source": acc_src, "amount": g_acc},
        "gst_parking": g_park,
        "gst_maintenance": g_maint,
        "total_gst": total_gst,
        "total_agreement_value": agreement,
        "total_p5": p5,
        "total_deal_value": agreement if inc else p5 + agreement,
    }
    if inc:
        out["cash_in_agreement"] = "include"
        out["agreement_base"] = base
    return out


def check_locked(price: dict, locked: dict | None):
    """REQ-408: the client's locked lines must equal the flat's saved cost."""
    if locked is None:
        return
    want = {
        "flat_value": price["flat"]["value"],
        "parking": price["parking"]["value"],
        "maintenance": price["maintenance"]["value"],
        "others_total": price["others_total"],
    }
    if any(k in locked and int(locked[k]) != v for k, v in want.items()):
        raise ApiError(409, "The flat's cost changed — review the price", "PRICE_CHANGED", {"current": want})


def three_totals(b: dict) -> dict:
    """REQ-440 / REQ-419: Total deal value / Total agreement value / Total P5 mode (paise) for any booking."""
    pr = b.get("pricing") or {}
    p = pr.get("price") if pr.get("model") == "3j-v2" else None
    if p:
        return {
            "total_deal_value_paise": p["total_deal_value"] * 100,
            "total_agreement_value_paise": p["total_agreement_value"] * 100,
            "total_p5_paise": p["total_p5"] * 100,
            "price_model": "new",
        }
    cash = b.get("cash_agreed_paise") or 0
    agr_gst = sum(ln.get("total_paise") or 0 for ln in b.get("other_charges") or [] if ln.get("code") == "AGR_GST")
    deal = pr.get("total_final_value_paise") or (b.get("agreement_value_paise") or 0) + agr_gst
    return {
        "total_deal_value_paise": deal,
        "total_agreement_value_paise": (b.get("account_agreed_paise") or 0) + agr_gst,
        "total_p5_paise": cash,
        "price_model": "old",
    }
