"""Phase 3A REQ-526…529: the one billing rule every stage split goes through.

"proportional" (old, and every booking without a tag): each share bills the plan's cumulative % — the exact maths of
dues_engine.next_raise, untouched. "p5_first": before the agreement Account is billed to at most 10 % of A and P5
takes the rest of the stage first; what neither can take is "held until agreement" (computed, never stored). After the
agreement each new increase fills P5 first, then Account. Callers bill max(0, target − billed), so totals telescope to
A, P and the GST total at 100 %."""

from services.money import pct_of, rupees_whole

P5_FIRST, PROPORTIONAL = "p5_first", "proportional"
CAP_PERCENT = 10
CATCH_UP_SOURCES = ("p5_balance", "agreement_catch_up")  # rule bills raised by amount that count as billed shares


def rule_of(booking: dict) -> str:
    return P5_FIRST if booking.get("billing_rule") == P5_FIRST else PROPORTIONAL


def is_agreed(booking: dict) -> bool:
    if (booking.get("plan_acceptance") or {}).get("marked_at"):
        return True
    return (booking.get("agreement") or {}).get("status") in ("Signed", "Registered")


def cap(A: int) -> int:
    return pct_of(A, CAP_PERCENT)


def step(A: int, P: int, s: float, agreed: bool, billed_c: int, billed_a: int) -> tuple[int, int, int]:
    """p5_first: (P5 to raise now, Account to raise now, held after this raise) at cumulative stage % s."""
    T = pct_of(A + P, s)
    if agreed:
        room = max(0, T - billed_c - billed_a)
        dc = max(0, min(room, P - billed_c))
        da = max(0, min(room - dc, A - billed_a))
        return dc, da, 0
    a_t = min(pct_of(A, s), cap(A))
    da = max(0, a_t - billed_a)
    c_t = min(P, T - max(a_t, billed_a))
    dc = max(0, c_t - billed_c)
    return dc, da, max(0, T - billed_c - dc - billed_a - da)


def held_total(booking: dict) -> int:
    """3D1: Account that waits for the agreement under P5-first (everything above the cap); 0 otherwise."""
    if rule_of(booking) != P5_FIRST or is_agreed(booking):
        return 0
    A = booking.get("account_agreed_paise") or 0
    return max(0, A - cap(A))


def held(booking: dict, s: float, billed_c: int, billed_a: int) -> int:
    """'Held until agreement' right now (0 for proportional or agreed bookings)."""
    if rule_of(booking) != P5_FIRST or is_agreed(booking):
        return 0
    return max(0, pct_of(booking["account_agreed_paise"] + booking["cash_agreed_paise"], s) - billed_c - billed_a)


def gst_target(total_paise: int, billed_a: int, A: int) -> int:
    """p5_first GST line: the GST total × Account billed / A, whole rupees, exactly the total once Account is full."""
    if not A or billed_a >= A:
        return total_paise
    return min(total_paise, rupees_whole(total_paise * billed_a // A))


def billed(demands: list[dict]) -> tuple[int, int]:
    """P5 / Account billed so far by the plan and the rule bills (manual / bounce / other-charge bills excluded)."""
    live = [
        d
        for d in demands
        if not d.get("voided") and (d.get("trigger_type") != "MANUAL" or d.get("source") in CATCH_UP_SOURCES)
    ]
    return sum(d.get("cash_demand_paise") or 0 for d in live), sum(d.get("account_demand_paise") or 0 for d in live)


def projection(booking: dict, cumulative: list[float]) -> list[tuple[int, int]]:
    """p5_first planned (P5, Account) per stage from nothing billed, before the agreement (allotment letter, portal)."""
    A, P, bc, ba, out = booking["account_agreed_paise"], booking["cash_agreed_paise"], 0, 0, []
    for s in cumulative:
        dc, da, _ = step(A, P, s, False, bc, ba)
        bc, ba = bc + dc, ba + da
        out.append((dc, da))
    return out
