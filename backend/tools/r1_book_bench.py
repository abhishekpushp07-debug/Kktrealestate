"""R1 Q-81: book build time and peak RSS, preview vs volume, in a fresh process per (db, preset, format). Read-only:
builds in memory, stores nothing. Usage: python -m tools.r1_book_bench --db kkt_volume --preset company --format pdf"""

import argparse
import asyncio
import json
import os
import pathlib
import resource
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


async def main(a):
    os.environ["DB_NAME"] = a.db
    from db import db
    from reports_universal import book as BK
    from reports_universal import engine as E
    from reports_universal import views as V

    user = await db.users.find_one({"email": "admin@kkt.in"}, {"_id": 0})
    keys = E.PRESETS[a.preset][1]
    t0 = time.perf_counter()
    ds = await E.dataset(user, {})
    b = V.build({}, ds, keys)
    t1 = time.perf_counter()
    from routers.universal import book_meta

    meta = await book_meta(user, E.PRESETS[a.preset][0], a.preset, {}, b, ds)  # V6: the real code / verify id
    if "customers" in keys and a.format == "pdf":
        b["detail"] = await E.customer_detail(ds)
    data = BK.pdf(b, keys, meta) if a.format == "pdf" else BK.xlsx(b, "https://example.invalid", keys)
    t2 = time.perf_counter()
    pages = data.count(b"/Type /Page") - data.count(b"/Type /Pages") if a.format == "pdf" else None
    out = {"db": a.db, "preset": a.preset, "format": a.format, "bookings": len(ds["rows"]), "pages": pages, "bytes": len(data),
           "data_s": round(t1 - t0, 2), "render_s": round(t2 - t1, 2), "total_s": round(t2 - t0, 2),
           "peak_rss_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)}  # fmt: skip
    if a.save:
        pathlib.Path(a.save).write_bytes(data)
    print(json.dumps(out))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--preset", default="company")
    ap.add_argument("--format", default="pdf")
    ap.add_argument("--save")
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)
    asyncio.run(main(a))
