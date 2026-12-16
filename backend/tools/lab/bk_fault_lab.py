"""phase-bk JRN-598 fault lab (scratch copies only): a server error after the flat claim leaves nothing behind.
In-process (the app over ASGI). The booking's number step is replaced by one that raises, so the error comes after
the flat claim, the status counts and the parking, inside the unit of work. Then:
- no booking row exists;
- the flat is Available again (no booking_id);
- the counter has not moved;
- the next real booking takes the very next number.
Run once against a standalone DB and once against a replica-set DB.
python tools/lab/bk_fault_lab.py --db kkt_bk_lab --who TS7404:9876574004:582913 --out F.json  (MONGO_URL picks the server)"""

import argparse
import asyncio
import json
import logging
import os
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


async def run(a):
    logging.disable(logging.CRITICAL)
    import httpx

    import uow
    from db import db
    from services import booking_series as BS

    await uow.detect_transaction_support()
    from server import app

    code, ph, pin = a.who.split(":")
    out = {"mode": uow.STATE["mode"]}
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app, raise_app_exceptions=False), base_url="http://lab", timeout=300
    ) as c:
        tok = (await c.post("/api/auth/staff/login", json={"code": code, "phone": ph, "pin": pin})).json()[
            "access_token"
        ]
        h = {
            "Authorization": "Bearer " + tok,
            "x-rate-limit-bypass": os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN") or "",
        }
        from core import company_scope as cs

        comp = await db.companies.find_one({"company_code": code}, {"_id": 0, "id": 1})
        cs.set_company(comp["id"])
        flats = await db.flats.find(
            {"status": "Available", "cost_ready": True, "is_deleted": {"$ne": True}}, {"_id": 0}
        ).to_list(50)
        flats = [
            x
            for x in flats
            if await db.payment_plan_assignments.find_one({"project_id": x["project_id"], "is_default": True})
        ]
        plan = await db.payment_plan_assignments.find_one({"project_id": flats[0]["project_id"], "is_default": True})
        cust = (await c.get("/api/customers", headers=h, params={"page_size": 5})).json()["items"][0]
        f = flats[0]
        body = {"flat_id": f["id"], "customer_id": cust["id"], "payment_plan_id": plan["payment_plan_id"],
                "booking_date": date.today().isoformat(),
                "price": {"discount_mode": "total", "discount_total": 0, "p5": 0, "cash_in_agreement": "ignore"}}  # fmt: skip
        cnt = lambda: db.counters.find_one(
            {"scope": "booking_number"}, {"_id": 0, "seq": 1, "key": 1}, sort=[("key", -1)]
        )  # noqa: E731
        before = {"counter": await cnt(), "bookings": await db.bookings.count_documents({}),
                  "flat": (await db.flats.find_one({"id": f["id"]}, {"_id": 0, "status": 1, "booking_id": 1}))}  # fmt: skip
        real = BS.insert_numbered

        async def boom(*_a, **_k):
            raise RuntimeError("lab: server error after the flat claim")

        BS.insert_numbered = boom
        try:
            r1 = await c.post("/api/bookings", headers=h, json=body)
        finally:
            BS.insert_numbered = real
        after = {"counter": await cnt(), "bookings": await db.bookings.count_documents({}),
                 "flat": (await db.flats.find_one({"id": f["id"]}, {"_id": 0, "status": 1, "booking_id": 1})),
                 "booking_rows_for_flat": await db.bookings.count_documents({"flat_id": f["id"]})}  # fmt: skip
        r2 = await c.post("/api/bookings", headers=h, json=body)
        n2 = r2.json().get("booking_number") if r2.status_code == 201 else None
        exp = (before["counter"] or {}).get("seq", 0) + 1
        out |= {"faulted_status": r1.status_code, "before": before, "after_fault": after, "next_status": r2.status_code,
                "next_number": n2, "expected_seq": exp}  # fmt: skip
        out["PASS"] = bool(r1.status_code == 500 and after["bookings"] == before["bookings"] and not after["booking_rows_for_flat"]
                           and after["flat"]["status"] == before["flat"]["status"] and not after["flat"].get("booking_id")
                           and after["counter"] == before["counter"]
                           and r2.status_code == 201 and n2 and int(re.search(r"(\d+)$", n2).group(1)) == exp)  # fmt: skip
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--who", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)
    rep = asyncio.run(run(a))
    Path(a.out).write_text(json.dumps(rep, indent=1, default=str))
    print(json.dumps(rep, default=str))
    return 0 if rep["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
