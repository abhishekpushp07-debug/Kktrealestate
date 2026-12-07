# CM Q-284 flush timing (untracked, lab copy only): N single-company flushes of one flat write's scopes, in-process,
# no HTTP load. argv: tree out.json mode(ctx|owners) n
import asyncio
import json
import sys
import time

TREE, OUT, MODE, N = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
sys.path.insert(0, TREE + "/backend")
from core import company_scope as cs  # noqa: E402
from db import db  # noqa: E402
from services import read_model_state as st  # noqa: E402
from services import read_models as rm  # noqa: E402

KKT = "182de9cf-682c-4b2b-9ded-57c88e7d418f"


async def main():
    with cs.use_company(KKT, "bench"):
        f = await db.flats.find_one({"status": "Available", "is_active": True}, {"_id": 0})
    out = []
    for i in range(N + 3):
        with cs.use_company(KKT, "bench"):
            await db.flats.update_one({"id": f["id"]}, {"$set": {"status": "Blocked" if i % 2 == 0 else "Available"}})
            await st.persist(project_id=f["project_id"], block_id=f["block_id"])
            rm._dirty["projects"].add(f["project_id"])
            rm._dirty["blocks"].add(f["block_id"])
        t = time.perf_counter()
        if MODE == "ctx":
            with cs.use_company(KKT, "job:read_model_sweep"):
                await rm.flush()
        else:
            await rm.flush_owners()
        if i >= 3:  # warm-up
            out.append(round((time.perf_counter() - t) * 1000, 2))
    with cs.use_company(KKT, "bench"):
        await db.flats.update_one({"id": f["id"]}, {"$set": {"status": "Available"}})
    json.dump(out, open(OUT, "w"))


asyncio.run(main())
