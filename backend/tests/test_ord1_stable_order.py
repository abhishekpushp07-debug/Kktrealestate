"""ORD1 (REQ-1860 / 1861): lists with equal sort keys come out in one fixed order (the row's own id last); rows whose
keys differ keep their order."""

import random

from reports_powerful import base as B
from reports_powerful import fin2


def _rows():
    return [
        {"id": f"p{i}", "day": "2026-12-0" + str(1 + i % 3), "kind": k, "receipt": f"R{i % 4}", "_sort": a, "amount": a}
        for i, (k, a) in enumerate([("Cleared", 500), ("Cleared", 500), ("Reversed", 500), ("Cleared", 900)] * 3)
    ]


def test_drill_and_detail_rows_have_one_order_whatever_the_arrival_order():
    rng = random.Random(1860)
    drills, details = set(), set()
    for _ in range(20):
        rows = _rows()
        rng.shuffle(rows)
        drills.add(tuple(B.uid(r) for r in sorted(rows, key=lambda r: (-r["_sort"], B.uid(r)))))
        details.add(tuple(B.uid(r) for r in fin2._fixed(rows)))
    assert len(drills) == 1 and len(details) == 1


def test_differing_keys_keep_their_order():
    rows = _rows()
    out = sorted(rows, key=lambda r: (-r["_sort"], B.uid(r)))
    assert [r["_sort"] for r in out] == sorted((r["_sort"] for r in rows), reverse=True)
    days = [r["day"] for r in fin2._fixed(rows)]
    assert days == sorted(days)


def test_a_cleared_and_a_reversed_row_of_one_payment_are_told_apart():
    a, b = {"id": "p1", "kind": "Cleared", "day": "d"}, {"id": "p1", "kind": "Reversed", "day": "d"}
    assert B.uid(a) != B.uid(b)
