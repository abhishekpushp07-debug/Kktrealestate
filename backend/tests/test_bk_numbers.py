"""phase-bk (REQ-1079…1083, JRN-595/596/597): a refused or lost booking save never uses up a booking number."""

import concurrent.futures as cf
import re

from tests.flat_claims import own_flats
from tests.test_a3_status import API, _book, _cust, _post
from tests.test_phase_a1a_powerful import _db


def _seq(n):
    return int(re.search(r"(\d+)$", n).group(1))


def _last(cid, fy):
    ns = [
        _seq(b["booking_number"])
        for b in _db().bookings.find({"company_id": cid, "booking_number": {"$regex": f"-{fy}-"}})
    ]
    return max(ns or [0]), ns


def test_races_and_refusals_leave_no_gap(admin_headers):
    flats = own_flats(API, admin_headers, 7)
    cust = _cust(admin_headers)
    one = flats[0]
    with cf.ThreadPoolExecutor(10) as ex:  # 5 on one flat + 5 on 5 different flats, all at once
        rs = list(
            ex.map(lambda i: _book(admin_headers, one if i < 5 else flats[i - 4], cust[i % len(cust)]["id"]), range(10))
        )
    codes = sorted(r.status_code for r in rs)
    assert codes.count(201) == 6 and codes.count(409) == 4, [(r.status_code, r.text[:120]) for r in rs]
    saved = [r.json() for r in rs if r.status_code == 201]
    cid = saved[0]["company_id"]
    fy = saved[0]["booking_number"].split("-")[1]
    mine = sorted(_seq(b["booking_number"]) for b in saved)
    assert mine == list(range(mine[0], mine[0] + 6)), mine  # the 4 losers took no number
    top, ns = _last(cid, fy)
    assert len(ns) == len(set(ns))  # no number twice
    assert _db().bookings.count_documents({"flat_id": one["id"], "status": "Active"}) == 1  # no double sale
    r = _post(admin_headers, "/bookings", {"flat_id": flats[-1]["id"], "customer_id": cust[0]["id"]})
    assert r.status_code == 422, r.text  # JRN-597: refused before anything is saved …
    nxt = _book(admin_headers, flats[-1], cust[0]["id"])
    assert nxt.status_code == 201, nxt.text
    assert (
        _seq(nxt.json()["booking_number"]) == _last(cid, fy)[0] == top + 1
    )  # … and the next save gets the next number
    assert re.fullmatch(r"BK-\d{4}-\d{4}", nxt.json()["booking_number"])  # format unchanged


def test_unique_booking_number_index_is_in_place(admin_headers):
    ix = _db().bookings.index_information()
    u = ix.get("booking_number_unique")
    assert u and u.get("unique") and u["key"] == [("company_id", 1), ("booking_number", 1)], ix.keys()
