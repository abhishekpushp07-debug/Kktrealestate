"""ORD3 (REQ-1863): FIN-1 / FIN-3 / FIN-5 / CUS-1 / CUS-2 / CUS-5 detail rows (the xlsx Data sheet) come out in one fixed order,
whatever order the database hands the bookings back in. Runs the engines in a real process on the test DB copy."""

import json
import os
import subprocess
import sys

from tests.conftest import TEST_DB

HERE = os.path.join(os.path.dirname(__file__), "..")

SCRIPT = r"""
import asyncio, json, sys
sys.path.insert(0, ".")
from core import company_scope as cs
from db import db
from deps import _current_roles_version
from services import rbac
from core.types import now_iso
from reports_powerful import base as B, cus1, cus2, cus5, fin1, fin3, fin5


async def main():
    with cs.platform("test: the admin"):
        u = await db.users.find_one({"email": "admin@kkt.in"}, {"_id": 0})
        u["permissions"] = sorted((await rbac.resolve(u, await _current_roles_version(), now_iso()))["permissions"])
    real, out = B.bookings, {}
    async def flipped(user, f):
        return list(reversed(await real(user, f)))
    with cs.use_company(u["company_id"], "test"):
        for name, m in (("FIN-1", fin1), ("FIN-5", fin5), ("CUS-1", cus1), ("CUS-2", cus2), ("CUS-5", cus5), ("FIN-3", fin3)):
            orders = []
            for fn in (real, flipped, real):
                B.bookings = fn
                r = await m.build(u, {})
                orders.append([json.dumps(B.uid(x)) + str(x.get("_sort")) for x in r["items"]])
            B.bookings = real
            out[name] = {"n": len(orders[0]), "same": orders[0] == orders[1] == orders[2]}
    print("ORD3RESULT " + json.dumps(out))

asyncio.run(main())
"""


def test_detail_rows_do_not_follow_the_read_order():
    env = {**os.environ, "DB_NAME": TEST_DB}
    p = subprocess.run([sys.executable, "-c", SCRIPT], cwd=HERE, env=env, capture_output=True, text=True, timeout=600)
    line = next((x for x in p.stdout.splitlines() if x.startswith("ORD3RESULT ")), None)
    assert p.returncode == 0 and line, p.stdout[-2000:] + p.stderr[-4000:]
    r = json.loads(line[len("ORD3RESULT ") :])
    print(r)
    assert all(v["n"] > 1 for v in r.values() if v is not r["CUS-5"]), r
    assert all(v["same"] for v in r.values()), r
