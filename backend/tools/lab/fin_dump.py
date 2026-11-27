"""A1-e: dump FIN-1..5 (several filter sets) from a code tree on a DB copy, to prove an optimisation changes no figure.
  python fin_dump.py <backend_dir> <db> <out.json> [--twice]"""

import asyncio
import json
import os
import sys
import time

src, dbname, out = sys.argv[1], sys.argv[2], sys.argv[3]
os.environ["DB_NAME"] = dbname
sys.path.insert(0, src)
os.chdir(src)
from db import db  # noqa: E402
from reports_powerful import fin1, fin2, fin3, fin4, fin5  # noqa: E402

B = {"FIN-1": fin1.build, "FIN-2": fin2.build, "FIN-3": fin3.build, "FIN-4": fin4.build, "FIN-5": fin5.build}
FS = [{}, {"as_of": "2026-09-30"}, {"from_date": "2026-04-01", "to_date": "2026-10-31"}]


async def main():
    u = await db.users.find_one({"email": "admin@kkt.in"}, {"_id": 0}) or await db.users.find_one({}, {"_id": 0})
    res, ms = {}, {}
    for p5 in (True, False):
        user = {**u, "permissions": ["reports.cash_vs_account.view"] if p5 else [], "role_scope": "all"}
        for code, fn in B.items():
            for i, f in enumerate(FS):
                for rep in range(2 if "--twice" in sys.argv else 1):
                    t = time.perf_counter()
                    r = await fn(user, dict(f))
                    ms[f"{code}/{i}/{p5}/{rep}"] = round((time.perf_counter() - t) * 1000)
                res[f"{code}/{i}/{p5}"] = r
    with open(out, "w") as fh:
        json.dump(res, fh, sort_keys=True, default=str)
    print(json.dumps(ms))


asyncio.run(main())
