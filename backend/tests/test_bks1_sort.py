"""BKS1 (12.0.4): ListParams.sort_spec splits a "-" default's sign (an unknown or missing sort gets the default, newest
first), and test-lineage rows sort last in the DB walk (paginate_tail_last), never per page."""

from services.hard_purge import TEST_RE, is_test, test_filter
from utils import ListParams


def _p(sort):
    p = ListParams.__new__(ListParams)
    p.sort = sort
    return p


def test_an_unknown_or_missing_sort_gets_the_default_with_its_sign():
    allowed = ["booking_date", "booking_number"]
    assert _p("name").sort_spec(allowed, "-booking_date") == [("booking_date", -1), ("id", 1)]
    assert _p("").sort_spec(allowed, "-booking_date") == [("booking_date", -1), ("id", 1)]
    assert _p("-bogus").sort_spec(allowed, "booking_number") == [("booking_number", 1), ("id", 1)]


def test_a_known_sort_is_honoured_as_before():
    allowed = ["booking_date", "booking_number"]
    assert _p("-booking_date").sort_spec(allowed, "-booking_date") == [("booking_date", -1), ("id", 1)]
    assert _p("booking_number").sort_spec(allowed, "-booking_date") == [("booking_number", 1), ("id", 1)]


def test_the_db_filter_matches_what_is_test_matches():
    f = test_filter("customer_name", "booking_number")
    assert [c["customer_name"]["$regex"] for c in f["$or"][:1]] == [TEST_RE.pattern]
    for v in ("ZZ App Test 3", "Load test buyer", "QA Tower", "Ravi Kumar", "Testament Homes", "BK-2627-0001"):
        assert is_test(v) == bool(TEST_RE.search(v))
