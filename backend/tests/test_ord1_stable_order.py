"""ORD1 (REQ-1860 / 1861): inside a report engine an unsorted find reads in natural order (whatever the plan) and a
sorted one gets _id after its keys; outside, finds are untouched."""

import asyncio

from core import company_scope as cs


class Cur:
    def __init__(self, k):
        self.sorts, self.k, self.hints = [], k, []

    def hint(self, h):
        self.hints.append(h)
        return self

    def sort(self, key, direction=None):
        self.sorts.append(key if direction is None else [(key, direction)])
        return self

    def limit(self, n):
        self.n = n
        return self

    async def to_list(self, n=None):
        return []


class Coll:
    def find(self, *a, **k):
        return Cur(k)


def _find(**k):
    return cs.ScopedCollection(Coll(), "zz_ord1_unscoped").find({}, **k)


def test_outside_a_report_engine_finds_are_untouched():
    c = _find()
    assert isinstance(c, Cur) and c.sorts == []


def test_report_engine_find_defaults_to_natural_order_and_appends_id_after_any_sort():
    with cs.stable_order():
        c = _find()
        asyncio.run(c.to_list(None))
        assert c._cur.hints == [[("$natural", 1)]] and c._cur.sorts == []
        h = _find().hint("by_day")
        asyncio.run(h.to_list(None))
        assert h._cur.hints == ["by_day"]
        c = _find().sort("day", -1).limit(5)
        asyncio.run(c.to_list(None))
        assert c._cur.sorts[-1] == [("day", -1), ("_id", 1)] and c._cur.n == 5 and c._cur.hints == []
        assert _find().sort([("a", 1), ("b", -1)])._cur.sorts[-1] == [("a", 1), ("b", -1), ("_id", 1)]
        assert _find().sort({"a": -1})._cur.sorts[-1] == [("a", -1), ("_id", 1)]
        assert _find().sort([("_id", -1)])._cur.sorts[-1] == [("_id", -1)]
        kw = _find(sort=[("amount", -1)])
        asyncio.run(kw.to_list(None))
        assert kw._cur.k["sort"] == [("amount", -1), ("_id", 1)] and kw._cur.sorts == [] and kw._cur.hints == []
    assert _find().sorts == []
