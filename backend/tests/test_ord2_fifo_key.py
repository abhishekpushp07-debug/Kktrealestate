"""ORD2 (REQ-1864 / 1865): two named total orders in allocation.py: history_key (posted, bill no.) for the ledger's
status FIFO and FIN-3, receipt_key (due, posted, bill no.) for new receipts. Statuses no longer depend on the
database read order, and FIN-3's bills equal the ledger's stored per-bill open (tools/fin3_ledger_law).
Engines run in a real process on the test DB copy."""

import json
import os
import re
import subprocess
import sys

from tests.conftest import TEST_DB

HERE = os.path.join(os.path.dirname(__file__), "..")


def _src(p):
    return open(os.path.join(HERE, p)).read()


def test_named_keys_shared_not_copied():
    al, lg, f3 = _src("services/allocation.py"), _src("services/ledger.py"), _src("reports_powerful/fin3.py")
    assert "def history_key(" in al and "def receipt_key(" in al
    assert "for d in sorted(demands, key=history_key):" in al and "items.sort(key=receipt_key)" in al
    assert "from services.allocation import explode, history_key" in lg and "key=history_key" in lg
    assert 'sorted(dem.get(r["id"], []), key=AL.history_key)' in f3
    for s in (al, lg):  # no second, drifting FIFO order left behind
        assert not re.search(r'sorted\(demands, key=lambda x: x\["posted_at"\]\)', s)


def _run(script):
    env = {**os.environ, "DB_NAME": TEST_DB}
    p = subprocess.run(
        [sys.executable, "-c", script], cwd=HERE, env=env, capture_output=True, text=True, timeout=900, check=False
    )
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
from reports_powerful import fin3, fin5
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
        f5 = await fin5.build(u, {})
    rows = LAW.check(bks, out["items"], out["debtors"], dem, clock.today().isoformat())
    b5 = LAW.check_fin5(bks, f5["items"], dem)
    excused, breaking = LAW.verdict(rows, named=False)
    print("ORD2RESULT " + json.dumps({"bookings": len(bks), "bills": len(out["items"]), "excused": [[r["booking"], r["kind"]] for r in excused],
                                      "breaking": breaking[:5], "n_breaking": len(breaking), "fin5_breaking": b5[:5]}, default=str))

asyncio.run(main())
"""


def test_fin3_bills_equal_the_ledger():
    r = _run(LAW)
    print({k: v for k, v in r.items() if k != "breaking"})
    assert r["bookings"] > 10 and r["bills"] > 10, r
    assert r["n_breaking"] == 0 and r["fin5_breaking"] == [], r


# BK-2627-0003 of "tscheck QA Builders A" (preview, 2026-12-21): nine ₹1,000 bills due 12-17 were posted AFTER the
# ₹41,01,000 bill due 12-18. Rebuilt here from its real figures: why statuses keep posted order (history_key).
def _bk0003():
    def dm(n, due, posted, cash, acct):
        return {"id": n, "demand_number": n, "due_date": due, "posted_at": posted, "cash_demand_paise": cash,
                "account_demand_paise": acct, "total_demand_paise": cash + acct}  # fmt: skip

    ds = [dm("DM-2627-0003", "2026-12-18", "2026-12-03T02:06:57", 41010000, 369090000),
          dm("DM-2627-0006", "2026-12-23", "2026-12-03T02:06:58", 0, 2500100)]  # fmt: skip
    ds += [dm(f"DM-2627-00{n}", "2026-12-17", f"2026-12-07T18:58:{n}", 0, 100000) for n in range(15, 24)]
    return {"id": "bk-0003", "booking_number": "BK-2627-0003", "company_id": "qa-a"}, ds, 1010300, 10104000


def test_bk_2627_0003_later_bills_never_take_money_received_before_them():
    from services import ledger
    from services.allocation import history_key, receipt_key

    _, ds, cp, ap = _bk0003()
    old = ledger._bill_fifo(ds, cp, ap, False, ledger._OLD_KEY)  # 12.2.8's posted-only order
    new = ledger._bill_fifo(ds, cp, ap, False, history_key)
    assert new == old  # 0 status / paid_parts change: recorded history stays where it was
    assert [new[f"DM-2627-00{n}"][0] for n in range(15, 24)] == ["Open"] * 9
    assert new["DM-2627-0003"][2]["account_paid_paise"] == 10104000
    by_receipt = ledger._bill_fifo(ds, cp, ap, False, receipt_key)  # a NEW receipt would go due-first instead
    assert by_receipt["DM-2627-0015"][0] == "Paid" and by_receipt != new


def _batch():  # three bills posted in one batch, read back in reverse bill-number order
    def dm(n):
        return {"id": n, "demand_number": n, "due_date": "2026-12-31", "posted_at": "2026-12-01T05:00:00",
                "cash_demand_paise": 0, "account_demand_paise": 100000, "total_demand_paise": 100000}  # fmt: skip

    return [dm("DM-3"), dm("DM-2"), dm("DM-1")]


def test_fifo_realign_audit_row(monkeypatch):
    import asyncio

    import utils
    from services import ledger
    from services.allocation import history_key

    calls = []

    async def fake(*a, **k):
        calls.append((a, k))

    monkeypatch.setattr(utils, "write_audit", fake)
    b, ds = {"id": "bk-x", "booking_number": "BK-X", "company_id": "c"}, _batch()
    old, new = (ledger._bill_fifo(ds, 0, 150000, False, k) for k in (ledger._OLD_KEY, history_key))
    assert old["DM-3"][0] == "Paid" and new["DM-1"][0] == "Paid" and new["DM-2"][0] == "Partially Paid"
    stored = [
        {**d, "status": old[d["id"]][0], "paid_paise": old[d["id"]][1], "paid_parts": old[d["id"]][2]} for d in ds
    ]
    asyncio.run(ledger._audit_fifo_realign(b, stored, new, old))
    assert len(calls) == 1, calls
    (_, action, etype, eid), kw = calls[0][0], calls[0][1]
    assert (action, etype, eid) == ("ledger.fifo_realign", "booking", "bk-x")
    assert [x["bill"] for x in kw["after"]["bills"]] == ["DM-1", "DM-3"] and "No money moved" in kw["after"]["note"]
    realigned = [
        {**d, "status": new[d["id"]][0], "paid_paise": new[d["id"]][1], "paid_parts": new[d["id"]][2]} for d in ds
    ]
    asyncio.run(ledger._audit_fifo_realign(b, realigned, new, old))  # already realigned: no second row
    _, ds3, cp, ap = _bk0003()  # read order == bill order (as on every copy measured): never fires
    o3, n3 = (ledger._bill_fifo(ds3, cp, ap, False, k) for k in (ledger._OLD_KEY, history_key))
    st3 = [{**d, "status": o3[d["id"]][0], "paid_paise": o3[d["id"]][1], "paid_parts": o3[d["id"]][2]} for d in ds3]
    asyncio.run(ledger._audit_fifo_realign(b, st3, n3, o3))
    assert len(calls) == 1, calls


KKT_REBUILD = r"""
import asyncio, json, sys
sys.path.insert(0, ".")
from core import company_scope as cs
from db import db
from services import ledger


async def main():
    with cs.platform("test: KKT"):
        co = await db.companies.find_one({"name": "KKT Constructions"}, {"_id": 0, "id": 1})
        bks = await db.bookings.find({"company_id": co["id"]}, {"_id": 0, "id": 1}).to_list(None)
    with cs.use_company(co["id"], "test"):
        for b in bks:
            await ledger.rebuild(b["id"])
        n = await db.audit_logs.count_documents({"company_id": co["id"], "action": "ledger.fifo_realign"})
    print("ORD2RESULT " + json.dumps({"bookings": len(bks), "realign_rows": n}))

asyncio.run(main())
"""


def test_kkt_rebuild_writes_no_realign_row():
    r = _run(KKT_REBUILD)
    print(r)
    assert r["bookings"] > 10 and r["realign_rows"] == 0, r
