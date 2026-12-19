"""SPD1 (BKS1 list cost): the tail-last list counts head + test-lineage tail in ONE pass and drops the $nor when no tail
row exists — same counts, same pages as the two full counts before (exact semantics of test_filter)."""

import asyncio
import os

from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

TEST_DB = os.environ.get("KKT_TEST_DB", "kkt_test")  # the harness's private copy (conftest), never DB_NAME


def _db():
    return MongoClient(os.environ["MONGO_URL"])[TEST_DB]


def test_one_pass_counts_equal_the_two_counts():
    import utils as U
    from services.hard_purge import test_filter

    sync = _db()

    async def run():
        cli = AsyncIOMotorClient(os.environ["MONGO_URL"])
        adb, seen = cli[TEST_DB], 0
        for coll, fields in (
            ("bookings", ("customer_name", "booking_number")),
            ("customers", ("full_name", "customer_code")),
        ):
            tail = test_filter(*fields)
            for cid in sync.companies.distinct("id"):
                q = {"company_id": cid}
                head, rest = {"$and": [q, {"$nor": [tail]}]}, {"$and": [q, tail]}
                want = (sync[coll].count_documents(head), sync[coll].count_documents(rest))
                got = await U._tail_counts(adb[coll], q, tail, head, rest)
                assert got == want, (coll, cid, got, want)
                seen += want[1]
        probe = sync["spd1_tail_probe_bk"]  # real bookings + 3L-named rows, so the tail path is exercised too
        probe.drop()
        rows = list(
            sync.bookings.find({}, {"_id": 0, "id": 1, "company_id": 1, "customer_name": 1, "booking_number": 1}).limit(
                300
            )
        )
        cid = rows[0]["company_id"]
        rows += [{"id": f"t{i}", "company_id": cid, "customer_name": n, "booking_number": f"BK-T{i}"}
                 for i, n in enumerate(["QA buyer", "load test 3", "Own-T0A1B"])]  # fmt: skip
        probe.insert_many(rows)
        tail = test_filter("customer_name", "booking_number")
        q = {"company_id": cid}
        head, rest = {"$and": [q, {"$nor": [tail]}]}, {"$and": [q, tail]}
        want = (probe.count_documents(head), probe.count_documents(rest))
        got = await U._tail_counts(adb["spd1_tail_probe_bk"], q, tail, head, rest)
        probe.drop()
        assert got == want and want[1] >= 3, (got, want)
        cli.close()
        return seen + want[1]

    assert asyncio.run(run()) > 0  # the copy has 3L test-lineage rows, so the tail path is really exercised
    assert U._tail_expr({"$or": [{"a": {"$regex": "x", "$options": "i"}}]}) is None  # other shapes keep the two counts


def test_tail_expr_matches_like_the_query_regex():
    import utils as U
    from services.hard_purge import TEST_RE, test_filter

    names = [
        "QA Tower buyer",
        "Ravi Kumar",
        "load test 7",
        "Own-T1A2B",
        "S1ACC lead",
        "Testing Ltd",
        "my test row",
        None,
        42,
    ]
    sync = _db()
    c = sync["spd1_tail_probe"]
    c.drop()
    c.insert_many([{"i": i, "customer_name": n, "booking_number": "BK-1"} for i, n in enumerate(names)])
    tail = test_filter("customer_name", "booking_number")
    by_query = sorted(d["i"] for d in c.find(tail))
    by_expr = sorted(d["i"] for d in c.aggregate([{"$match": {"$expr": U._tail_expr(tail)}}]))
    by_python = sorted(i for i, n in enumerate(names) if isinstance(n, str) and TEST_RE.search(n))
    c.drop()
    assert by_query == by_expr == by_python
