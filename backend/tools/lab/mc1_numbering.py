"""MC1c Q-192 / JRN-546: KKT's next number in every series is exactly the no-MC1 prediction (the counter's seq + 1),
taken through the guarded allocator in KKT's context. --peek (preview): no number is used — the guarded read must hit
the very counter document the old code would have hit. Otherwise (lab copies only) one number per series is drawn.
DB_NAME=<copy> python tools/lab/mc1_numbering.py [--peek] --out F"""

import argparse
import asyncio
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


async def main(peek: bool, out: str):
    from core import company_scope as cs
    from db import _db_raw
    from services import company_home
    from utils import next_number

    await company_home.refresh_modes()
    home = await company_home.load_home(persist=False)
    raw = await _db_raw.counters.find({}, {"scope": 1, "key": 1, "seq": 1, "company_id": 1}).to_list(None)
    rows, bad = [], []
    with cs.use_company(home, "mc1_numbering"):
        from db import db

        for c in raw:
            pred = c["seq"] + 1
            if peek:
                got = await db.counters.find_one({"scope": c["scope"], "key": c["key"]}, {"seq": 1})
                ok = got is not None and got["_id"] == c["_id"] and got["seq"] + 1 == pred
                rows.append({"scope": c["scope"], "key": c["key"], "predicted": pred, "same_doc": ok})
            else:
                n = await next_number(c["scope"], c["key"])
                ok = n == pred
                rows.append({"scope": c["scope"], "key": c["key"], "predicted": pred, "got": n})
            if not ok:
                bad.append(rows[-1])
    rep = {"db": os.environ["DB_NAME"], "peek": peek, "enforced": "counters" in cs.MODES, "series": len(rows),
           "q192_differing": len(bad), "bad": bad[:20],
           "counter_index": sorted((await _db_raw.counters.index_information()).keys())}  # fmt: skip
    json.dump(rep | {"rows": rows}, open(out, "w"), indent=1, default=str)
    print(json.dumps(rep, default=str))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--peek", action="store_true")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    asyncio.run(main(a.peek, a.out))
