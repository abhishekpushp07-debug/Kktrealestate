"""ORD2 (REQ-1864 / 1865): one oldest-first key (allocation.fifo_key) for the ledger's status FIFO, receipt allocation
and FIN-3. The ledger's statuses no longer depend on the database read order, and FIN-3's bills equal the ledger's
stored per-bill open (tools/fin3_ledger_law). The engines run in a real process on the test DB copy."""

import json
import os
import re
import subprocess
import sys

from tests.conftest import TEST_DB

HERE = os.path.join(os.path.dirname(__file__), "..")


def _src(p):
    return open(os.path.join(HERE, p)).read()


def test_one_shared_key_not_a_copy():
    al, lg, f3 = _src("services/allocation.py"), _src("services/ledger.py"), _src("reports_powerful/fin3.py")
    assert "def fifo_key(" in al and "for d in sorted(demands, key=fifo_key):" in al and "items.sort(key=fifo_key)" in al
    assert "from services.allocation import explode, fifo_key" in lg and "for d in sorted(demands, key=fifo_key):" in lg
    assert 'sorted(dem.get(r["id"], []), key=AL.fifo_key)' in f3
    for s in (al, lg):  # no second, drifting FIFO order left behind
        assert not re.search(r'sorted\(demands, key=lambda x: x\["posted_at"\]\)', s)


def _run(script):
    env = {**os.environ, "DB_NAME": TEST_DB}
    p = subprocess.run([sys.executable, "-c", script], cwd=HERE, env=env, capture_output=True, text=True, timeout=900)
    line = next((x for x in p.stdout.splitlines() if x.startswith("ORD2RESULT ")), None)
    assert p.returncode == 0 and line, p.stdout[-2000:] + p.stderr[-4000:]
    return json.loads(line[len("ORD2RESULT ") :])


REVERSED = r"""
import asyncio, json, sys
sys.path.insert(0, ".")
from collections import Counter
from core import company_scope as cs
from db import db
from services import ledger


class _Rev:
    def __init__(self, cur): self.cur = cur
    async def to_list(self, n): return list(reversed(await self.cur.to_list(n)))
class _Dem:
    def __init__(self, c): self.c = c
    def find(self, *a, **k): return _Rev(self.c.find(*a, **k))
    def __getattr__(self, n): return getattr(self.c, n)
class _Db:
    def __getattr__(self, n): return _Dem(db.demands) if n == "demands" else getattr(db, n)


async def main():
    with cs.platform("test: every booking"):
        bks = await db.bookings.find({"deleted_at": None}, {"_id": 0, "id": 1, "company_id": 1}).to_list(None)
    n = ties = differ = 0
    for b in bks:
        with cs.use_company(b["company_id"], "test"):
            ds = await db.demands.find({"booking_id": b["id"], "voided": {"$ne": True}}, {"_id": 0, "posted_at": 1}).to_list(None)
            if len(ds) < 2:
                continue
            n += 1
            ties += any(v > 1 for v in Counter(d["posted_at"] for d in ds).values())
            a = await ledger.compute(b["id"])
            ledger.db = _Db()
            try:
                r = await ledger.compute(b["id"])
            finally:
                ledger.db = db
            if sorted(map(str, a.get("bill_writes") or [])) != sorted(map(str, r.get("bill_writes") or [])) or a.get("summary") != r.get("summary"):
                differ += 1
    print("ORD2RESULT " + json.dumps({"bookings": n, "with_posted_at_ties": ties, "differ": differ}))

asyncio.run(main())
"""


def test_ledger_statuses_do_not_follow_the_read_order():
    r = _run(REVERSED)
    print(r)
    assert r["bookings"] > 10 and r["with_posted_at_ties"] > 0, r  # the batch-posted ties are really exercised
    assert r["differ"] == 0, r


LAW = r"""
import asyncio, json, sys
sys.path.insert(0, ".")
from core import company_scope as cs
from core.types import now_iso
from db import db
from deps import _current_roles_version
from reports_powerful import fin3
from services import clock, rbac
from services import definitions as D
from tools import fin3_ledger_law as LAW


async def main():
    with cs.platform("test: the admin"):
        u = await db.users.find_one({"email": "admin@kkt.in"}, {"_id": 0})
        u["permissions"] = sorted((await rbac.resolve(u, await _current_roles_version(), now_iso()))["permissions"])
    with cs.use_company(u["company_id"], "test"):
        out = await fin3.build(u, {})
        bks = {b["id"]: b["booking_number"] for b in await db.bookings.find(
            {"company_id": u["company_id"], "status": {"$in": D.LIVE_BOOKING_STATUSES}}, {"_id": 0, "id": 1, "booking_number": 1}).to_list(None)}
        dem = await db.demands.find({"booking_id": {"$in": list(bks)}, "voided": {"$ne": True}}, {"_id": 0}).to_list(None)
    rows = LAW.check(bks, out["items"], out["debtors"], dem, clock.today().isoformat())
    excused, breaking = LAW.verdict(rows, named=False)
    print("ORD2RESULT " + json.dumps({"bookings": len(bks), "bills": len(out["items"]), "excused": [[r["booking"], r["kind"]] for r in excused],
                                      "breaking": breaking[:5], "n_breaking": len(breaking)}, default=str))

asyncio.run(main())
"""


def test_fin3_bills_equal_the_ledger():
    r = _run(LAW)
    print({k: v for k, v in r.items() if k != "breaking"})
    assert r["bookings"] > 10 and r["bills"] > 10, r
    assert r["n_breaking"] == 0, r
