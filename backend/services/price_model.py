"""Phase 3J — the flat-cost / booking-price money model (REQ-386…424). Whole rupees; per sq ft = × saleable area.

Flat value − Discount = Flat after discount; + Parking = Flat + parking = Cash + In account;
GST on account (auto 1 % ≤ ₹45,00,000 else 5 %); Agreement = Account + GST; Package = Agreement + Cash;
Final = Package + Maintenance + its GST + Other costs + their GST."""

from decimal import ROUND_HALF_UP, Decimal

from utils import ApiError

GST_THRESHOLD = 45_00_000
AUTO_CHARGE_GST = 18.0
MODES = ("per_sqft", "fixed")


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
    flat = (
        round_rule(line_amount(cost.get("flat"), area), rounding)
        if (cost.get("flat") or {}).get("mode") == "per_sqft"
        else line_amount(cost.get("flat"), area)
    )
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


def is_ready(area: float | None, cost: dict | None, rounding: str | None = None) -> bool:
    if not area or not cost:
        return False
    try:
        return cost_totals(cost, area, rounding)["flat"] > 0
    except ApiError:
        return False


def _rate(v, auto: float) -> tuple[float, str]:
    if v is None:
        return auto, "auto"
    v = float(v)
    if not 0 <= v <= 28:
        raise ApiError(422, "GST rate must be between 0 % and 28 %", "VALIDATION_ERROR")
    return v, "set"


def _discount(inp: dict, area: float, flat_value: int) -> int:
    if inp.get("discount_mode") == "per_sqft":
        d = rnd(Decimal(str(inp.get("discount_rate") or 0)) * Decimal(str(area)))
    else:
        d = int(inp.get("discount_total") or 0)
    if d < 0 or d > flat_value:
        raise ApiError(422, "The discount can't be more than the flat value", "DISCOUNT_TOO_HIGH")
    return d


def _split(inp: dict, fp: int) -> tuple[int, int]:
    cash = inp.get("cash")
    if cash is None:
        raise ApiError(422, "Type the cash component (0 is allowed)", "CASH_MISSING")
    cash = int(cash)
    account = fp - cash
    if inp.get("account") is not None and int(inp["account"]) != account:
        raise ApiError(422, "Cash + In account must add up to Flat + parking", "SPLIT_MISMATCH")
    if cash < 0 or account < 0:
        raise ApiError(422, "Cash can't be more than Flat + parking", "SPLIT_MISMATCH")
    if account == 0:
        raise ApiError(422, "In account can't be ₹0 — the agreement needs a value", "ACCOUNT_ZERO")
    return cash, account


def compute(cost: dict, area: float, inp: dict, rounding: str | None = None) -> dict:
    """Every figure of the price card from the flat's saved cost + the three editable inputs."""
    t = cost_totals(cost, area, rounding)
    disc = _discount(inp, area, t["flat"])
    fad = t["flat"] - disc
    fp = fad + t["parking"]
    cash, account = _split(inp, fp)
    acc_rate, acc_src = _rate(inp.get("gst_account_percent"), auto_account_rate(account))
    gst = gst_of(account, acc_rate)
    m_rate, m_src = _rate(inp.get("maint_gst_percent"), AUTO_CHARGE_GST)
    m_gst = gst_of(t["maintenance"], m_rate)
    og_in = inp.get("others_gst_percent") or []
    others = []
    for i, o in enumerate(cost.get("others") or []):
        r, src = _rate(og_in[i] if i < len(og_in) else None, AUTO_CHARGE_GST)
        others.append(
            {**o, "amount": t["others"][i], "gst_percent": r, "gst_source": src, "gst": gst_of(t["others"][i], r)}
        )
    o_gst = sum(o["gst"] for o in others)
    agreement = account + gst
    package = agreement + cash
    return {
        "model": "3j",
        "area": area,
        "flat": {**(cost.get("flat") or {}), "value": t["flat"]},
        "discount": {
            "mode": inp.get("discount_mode") or "total",
            "rate": inp.get("discount_rate"),
            "amount": disc,
        },
        "flat_after_discount": fad,
        "parking": {**(cost.get("parking") or {}), "value": t["parking"]},
        "flat_plus_parking": fp,
        "cash": cash,
        "account": account,
        "gst_account": {"percent": acc_rate, "source": acc_src, "amount": gst},
        "agreement_value": agreement,
        "package": package,
        "maintenance": {**(cost.get("maintenance") or {}), "value": t["maintenance"]},
        "maintenance_gst": {"percent": m_rate, "source": m_src, "amount": m_gst},
        "others": others,
        "others_total": t["others_total"],
        "others_gst": o_gst,
        "final": package + t["maintenance"] + m_gst + t["others_total"] + o_gst,
    }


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
