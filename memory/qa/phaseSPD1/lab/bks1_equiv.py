"""SPD1: old (12.2.2) vs new paginate_tail_last on one copy with test-lineage rows: same items, totals, cursors, every page."""

import asyncio
import importlib.util
import json
import os
import sys

NEW = "/root/spd1wt/backend"
sys.path.insert(0, NEW)
from tools._env import bind_db  # noqa: E402

bind_db(os.environ["SPD1_DB"])
import utils as U  # noqa: E402
from core import company_scope as cs  # noqa: E402
from db import db  # noqa: E402
from services.hard_purge import test_filter  # noqa: E402

spec = importlib.util.spec_from_file_location("utils_old", "/root/r12bkwt/backend/utils.py")
O = importlib.util.module_from_spec(spec)
spec.loader.exec_module(O)


async def main():
    res = {"pages": 0, "diff": 0, "tail_rows": {}}
    cs.PLATFORM.set("spd1 equivalence lab")
    companies = [c["id"] async for c in db.companies.find({}, {"_id": 0, "id": 1})]
    for cid in companies:
        tok = cs.COMPANY.set(cid)
        for coll, fields, sorts in (("bookings", ("customer_name", "booking_number"), ["-booking_date", "booking_number", "customer_name"]),
                                    ("customers", ("full_name", "customer_code"), ["full_name", "-created_at"])):  # fmt: skip
            tail = test_filter(*fields)
            q = {"company_id": cid}
            res["tail_rows"][f"{cid[:8]}/{coll}"] = await db[coll].count_documents({"$and": [q, tail]})
            for s in sorts:
                sort = [(s.lstrip("-"), -1 if s.startswith("-") else 1), ("id", 1)]
                for ps in (7, 50):
                    for page in range(1, 40):
                        p = U.ListParams(page=page, page_size=ps, search=None, sort="x", include_inactive=False, cursor=None, limit=None,
                                        format=None, with_total=None, fields=None, include=None, exact=False)  # fmt: skip
                        a = await O.paginate_tail_last(db[coll], q, p, sort, tail)
                        b = await U.paginate_tail_last(db[coll], q, p, sort, tail)
                        res["pages"] += 1
                        if json.dumps(a, sort_keys=True, default=str) != json.dumps(b, sort_keys=True, default=str):
                            res["diff"] += 1
                            print("DIFF", coll, s, ps, page)
                        if not a["items"]:
                            break
        cs.COMPANY.reset(tok)
    print(json.dumps(res))


asyncio.run(main())
