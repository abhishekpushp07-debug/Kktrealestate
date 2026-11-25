"""3A Q-87: the P5-first billing rule — the owner's worked example and 1,000 random plans (500 per txn mode), with the
telescoping, cap and GST invariants. 3O: Account overflows past Cap once P5 is fully billed, so nothing is ever held."""

import random

import pytest

from services import billing_rule as BR
from services.money import pct_of

L = 100_000 * 100  # ₹1 lakh in paise


def _run(A, P, stages, agree_at=None, ask_at=None, gst=0):
    bc = ba = g = 0
    rows = []
    for i, s in enumerate(stages):
        agreed = agree_at is not None and i >= agree_at
        if ask_at is not None and i == ask_at and not agreed:
            bc = max(bc, P)  # "Ask for full P5": one bill for the unbilled P5
        if agree_at is not None and i == agree_at:  # agreement save: catch-up to the after-agreement state
            dc, da, _ = BR.step(A, P, stages[i - 1] if i else 0, True, bc, ba)
            bc, ba = bc + dc, ba + da
        dc, da, held = BR.step(A, P, s, agreed, bc, ba)
        assert dc >= 0 and da >= 0 and held == 0  # 3O REQ-654: held is always 0
        bc, ba = bc + dc, ba + da
        assert bc <= P and ba <= A, (bc, ba, A, P)
        if not agreed:
            assert ba <= BR.cap(A) or bc == P  # 3O REQ-651: past Cap only once P5 is fully billed
        g = BR.gst_target(gst, ba, A)
        rows.append((s, ba, bc, held, g))
    return rows


def test_worked_example_exact():
    A, P = 40 * L, 60 * L
    rows = _run(A, P, [10, 50, 70, 90], gst=pct_of(A, 1))
    assert [(r[1], r[4], r[2], r[3]) for r in rows] == [
        (4 * L, 4_000_00, 6 * L, 0),
        (4 * L, 4_000_00, 46 * L, 0),
        (10 * L, 10_000_00, 60 * L, 0),  # 3O: 70 % bills ₹6 L Account past Cap (was ₹6 L held)
        (30 * L, 30_000_00, 60 * L, 0),  # 3O: 90 % bills ₹20 L more (was ₹26 L held)
    ]
    # agreement at 90 %: nothing outstanding, so no catch-up (REQ-655); 100 % fills the rest
    rows = _run(A, P, [10, 50, 70, 90, 90, 100], agree_at=4, gst=pct_of(A, 1))
    assert rows[4][1:] == (30 * L, 60 * L, 0, 30_000_00)
    assert rows[5][1:] == (40 * L, 60 * L, 0, 40_000_00)


def _plan(rnd):
    n = rnd.randint(1, 12)
    cuts = sorted({round(rnd.uniform(0.5, 99.5), 2) for _ in range(n - 1)})
    return cuts + [100.0]


@pytest.mark.parametrize("mode", ["standalone", "replica"])
def test_random_plans_telescope(mode):
    rnd = random.Random(f"3A-{mode}")
    for _ in range(500):
        stages = _plan(rnd)
        A = rnd.choice([1, 100, rnd.randint(1, 900) * L + rnd.randint(0, 99) * 100 + rnd.randint(0, 99)])
        P = rnd.choice([0, 1, rnd.randint(0, 900) * L + rnd.randint(0, 9999)])
        gst = pct_of(A, rnd.choice([1, 5, 12, 18]))
        agree = rnd.choice([None, rnd.randrange(len(stages))])
        ask = rnd.choice([None, rnd.randrange(len(stages))])
        rows = _run(A, P, stages, agree, ask, gst)
        D = A + P
        nothing_early = ask is None and agree is None
        for s, ba, bc, held, g in rows:
            if nothing_early:
                assert ba + bc == pct_of(D, s), (A, P, s)  # REQ-657
            assert 0 <= g <= gst
        s, ba, bc, held, g = rows[-1]
        if agree is not None:  # both shares exactly 100 % at the last stage, GST total with no drift
            assert (ba, bc, held, g) == (A, P, 0, gst), (A, P, stages, agree, ask)
        else:
            assert (bc, ba, held) == (P, A, 0)  # 3O: both shares full at 100 % even before agreement


def test_proportional_is_untouched():
    from services.dues_engine import next_raise, rule_raise

    b = {"cash_agreed_paise": 60 * L + 37, "account_agreed_paise": 40 * L + 11, "billing_rule": "proportional"}
    billed, cum = [0, 0], 0.0
    for p in [10, 15.5, 24.5, 30, 20]:
        assert rule_raise(b, cum, p, billed) == next_raise(b, cum, p)
        cum = next_raise(b, cum, p)[2]
    assert billed == [0, 0]
    assert BR.rule_of({}) == BR.PROPORTIONAL  # untagged bookings are proportional


def test_waiver_reduces_p_and_reproportion_targets():
    A, P = 40 * L, 60 * L
    # a P5 waiver of ₹10 L before the agreement: P becomes ₹50 L, the rule just bills less P5
    dc, da, held = BR.step(A, P - 10 * L, 70, False, 0, 0)
    assert (dc, da, held) == (50 * L, 13 * L, 0)  # 70 % of ₹90 L = ₹63 L → ₹50 L P5 + ₹13 L Account (3O: overflow)
    # revision after the agreement (absolute targets from nothing billed): P5 first, then Account
    assert BR.step(A, P, 80, True, 0, 0) == (60 * L, 20 * L, 0)


@pytest.mark.parametrize("mode", ["standalone", "replica"])
def test_random_waivers_revisions_override(mode):
    """P5 waivers mid-plan, revisions after the agreement, override (billing ignores payment state): never a negative
    bill, never over a share, held always 0 (3O), and both shares reach A / P at 100 % after agreement."""
    rnd = random.Random(f"3A-w-{mode}")
    for _ in range(500):
        stages = _plan(rnd)
        A = rnd.randint(1, 900) * L + rnd.randint(0, 9999)
        P = rnd.choice([0, 1, rnd.randint(0, 900) * L + rnd.randint(0, 9999)])
        waive_at, agree_at = rnd.randrange(len(stages)), rnd.randrange(len(stages))
        bc = ba = 0
        for i, s in enumerate(stages):
            if i == waive_at:  # a waiver can't take P below what is already billed
                P = max(bc, P - rnd.randint(0, P // 2 + 1))
            agreed = i >= agree_at
            if i == agree_at and rnd.random() < 0.5:  # revision after agreement: A changes, never below billed
                A = max(ba, A + rnd.randint(-A // 4, A // 4))
            dc, da, held = BR.step(A, P, s, agreed, bc, ba)
            assert dc >= 0 and da >= 0 and held == 0
            bc, ba = bc + dc, ba + da
            assert bc <= P and ba <= A
            if agreed:
                assert bc + ba >= pct_of(A + P, s)
            else:
                assert ba <= BR.cap(A) or bc == P
        assert (bc, ba) == (P, A), (A, P, stages, waive_at, agree_at)
