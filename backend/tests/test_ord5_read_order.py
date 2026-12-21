"""ORD5 (REQ-1866 / 1867): list engines outside FIN / CUS end in a total order, not the database read order. The Home
"Overdue" attention list is the 8 largest overdue balances chosen in the read itself: balance desc, due date asc
(older = more urgent), bill number; no unsorted capped read."""

import os
import re

import requests

from tests.test_a3_status import API

HERE = os.path.join(os.path.dirname(__file__), "..")


def _src(p):
    return open(os.path.join(HERE, p)).read()


def test_home_overdue_top8_is_chosen_in_a_sorted_read():
    s = _src("routers/home.py")
    assert '{"$sort": {"balance_paise": -1, "due_date": 1, "demand_number": 1}}' in s and '{"$limit": 8}' in s
    assert ".to_list(2000)" not in s and "overdue[:8]" not in s


def test_home_overdue_follows_the_rule(admin_headers):
    r = requests.get(f"{API}/dashboard/home", headers=admin_headers, timeout=60)
    assert r.status_code == 200, r.text
    od = r.json()["attention"]["overdue"]
    assert len(od) <= 8 and all(d["days"] > 0 for d in od)
    keys = [(-d["balance_paise"], d["due_date"], d["demand_number"]) for d in od]
    assert keys == sorted(keys), keys


def test_list_engines_carry_a_final_tie_breaker():
    want = {
        "routers/reports.py": [
            'key=lambda r: (-r["due_paise"], r["booking_number"])',
            '"_id.block_id": 1, "_id.seq": 1, "_id.name": 1, "_id.pct": 1, "_id.live": -1',
            'rows.sort(key=lambda r: (r["cancelled_at"] or "", r["booking_number"]))',
            '{"$sort": {"count": -1, "_id": 1}}',
            'key=lambda x: (-x["total"], x["category"])',
        ],
        "routers/reports_i.py": [
            'per_booking.sort(key=lambda p: p["booking_number"])',
            'lines.sort(key=lambda l: l["booking_number"])',
            '(-r["demanded_paise"], r["group"])',
        ],
        "routers/projects.py": ['key=lambda u: (at.get(u["id"], 0), u["id"])'],
        "routers/construction.py": ['x["expected_date"] or "", x["booking_number"]'],
        "routers/crm.py": ['str(sorted(e["refs"].items()))'],
        "routers/universal.py": ['.sort([("name", 1), ("id", 1)])'],
        "routers/templates.py": ['pp.sort(key=lambda p: (pos.get(p["id"], 0), p["id"]))'],
        "services/agreement.py": ['-(r["days_in_status"] or 0), r["booking_number"]'],
    }
    for f, needles in want.items():
        s = _src(f)
        for n in needles:
            assert n in s, (f, n)
    assert not re.search(r'sorted\(g\.values\(\), key=lambda r: -r\["\w+"\]\)', _src("routers/reports_i.py"))
