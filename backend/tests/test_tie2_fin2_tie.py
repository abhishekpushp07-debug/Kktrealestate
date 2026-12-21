"""TIE2 (REQ-1856, JRN-1237): FIN-2 names the same "brought the most" mode on a tie, whatever order rows arrive in."""

import random

from reports_powerful import fin2


def _rows():
    return [
        {"mode_code": "CASH", "mode": "P5 mode", "n": 2, "amount": 50_000_00},
        {"mode_code": "CHEQUE", "mode": "Cheque", "n": 2, "amount": 50_000_00},
        {"mode_code": "NEFT_RTGS", "mode": "NEFT / RTGS", "n": 3, "amount": 50_000_00},
        {"mode_code": "UPI", "mode": "UPI", "n": 9, "amount": 1_000_00},
    ]


def _winner(rows):
    total = sum(r["amount"] for r in rows)
    t = {"collected": total, "prev": 0, "receipts": 16, "avg": total // 16}
    t.update(in_hand=0, in_hand_n=0, bounced=0, bounced_n=0)
    return [s for s in fin2.insights(t, sorted(rows, key=fin2._mode_rank), [], True) if "brought the most" in s]


def test_tie_goes_to_more_receipts_then_display_order_in_any_row_order():
    rng = random.Random(1856)
    seen = set()
    for _ in range(20):
        rows = _rows()
        rng.shuffle(rows)
        order = [r["mode_code"] for r in sorted(rows, key=fin2._mode_rank)]
        assert order == ["NEFT_RTGS", "CASH", "CHEQUE", "UPI"]
        seen.add(tuple(_winner(rows)))
    assert len(seen) == 1 and next(iter(seen))[0].startswith("NEFT / RTGS brought the most")


def test_bigger_amount_still_wins_and_unknown_modes_sort_last():
    rows = [
        {"mode_code": "ZZ_NEW", "mode": "New", "n": 1, "amount": 10},
        {"mode_code": "LOAN_DISBURSEMENT", "mode": "Loan", "n": 1, "amount": 10},
        {"mode_code": "DD", "mode": "DD", "n": 1, "amount": 11},
        {"mode_code": None, "mode": "—", "n": 1, "amount": 10},
    ]
    assert [r["mode_code"] for r in sorted(rows, key=fin2._mode_rank)] == ["DD", "LOAN_DISBURSEMENT", None, "ZZ_NEW"]
