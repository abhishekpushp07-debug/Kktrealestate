"""A4 Q-156 leak scan (lab, read-only): every PRJ output a no-P5 viewer receives must carry no P5 value, count or label.
The builders run in-process for a no-P5 copy of the admin (same scope, P5 permission removed), through the router's own
public shaping (_public); the serialized JSON is searched for P5 words and for every P5-only figure the admin sees.
Usage: DB_NAME=<db> a4_leak.py"""

import asyncio
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from db import db
from reports_powerful.base import P5_PERM
from routers.powerful import BUILDERS, _public

WORDS = re.compile(r"\bp5\b|p5_|cash|total deal|\bdeal\b|discount|realised rate|average rate|avg_rate", re.I)


async def main():
    me = await db.users.find_one({"email": "admin@kkt.in"}, {"_id": 0})
    role = await db.roles.find_one({"id": me["role_id"]}, {"_id": 0, "permissions": 1})
    admin = {**me, "permissions": role["permissions"]}
    ao = {**admin, "permissions": [p for p in role["permissions"] if p != P5_PERM]}
    hits = 0
    for code in ("PRJ-1", "PRJ-2", "PRJ-3", "PRJ-4", "PRJ-5"):
        a = await BUILDERS[code](admin, {})
        o = _public(await BUILDERS[code](ao, {}))
        text = json.dumps(o, default=str)
        words = sorted({m.group(0).lower() for m in WORDS.finditer(text)})
        # P5-only figures: values the admin sees under a P5 key that are not also an Account / shared figure
        shared = {v for k, v in _walk(a) if not re.search("p5", k, re.I) and isinstance(v, int)}
        p5_vals = {v for k, v in _walk(a) if re.search("p5", k, re.I) and isinstance(v, int) and v > 0} - shared
        same = sorted(v for k, v in _walk(o) if isinstance(v, int) and v in p5_vals and v > 1000)
        hits += len(words) + len(same)
        print(f"{code}: account_only={o['account_only']} P5 words {words or 0} · P5 figures {same[:5] or 0}")
    print(f"Q-156 leaks: {hits}")
    sys.exit(1 if hits else 0)


def _walk(x, k=""):
    if isinstance(x, dict):
        for kk, v in x.items():
            yield from _walk(v, kk)
    elif isinstance(x, list):
        for v in x:
            yield from _walk(v, k)
    else:
        yield k, x


asyncio.run(main())
