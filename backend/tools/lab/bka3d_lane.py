"""phase-bka3d LANE1 (measure only, no change): the owner-app reader lane's cost per call, by piece, in-process on a
scratch copy: turn gate, _home + data stamp, the cached-key path's fresh user/company check (_still_on), a full key
check (_check: link, user, company, rights — the path after any audited write), the last_seen write (once a minute),
the reader rate-limit write, and device() + reader end to end.
python tools/lab/bka3d_lane.py --base URL --db DB --out F.json [--n 300]"""

import argparse
import asyncio
import json
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oa2_common import Lab


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=300)
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)
    L = Lab(a.base, a.db)
    L.people(("owner",))
    L.db.owner_app_links.update_many({"device_id": {"$regex": "^dev-bka3d"}}, {"$set": {"status": "unlinked"}})
    key = L.link("owner", "dev-bka3d-lane")

    async def go():
        from starlette.requests import Request

        import core.company_scope as cs
        from deps import enforce_rate_limit
        from routers import owner_app as OA
        from services import ttlcache

        req = Request({"type": "http", "method": "GET", "path": "/api/owner-app/v1/sales/bookings", "headers":
                       [(b"authorization", f"Bearer {key}".encode())], "client": ("127.0.0.1", 1), "query_string": b""})  # fmt: skip
        home = await OA._home()
        link, user, *_ = await OA._check(req, home, key)

        async def t(f):
            out = []
            for _ in range(a.n):
                t0 = time.perf_counter()
                await f()
                out.append((time.perf_counter() - t0) * 1000)
            return {"median_ms": round(statistics.median(out), 3), "p95_ms": round(sorted(out)[int(a.n * 0.95)], 3)}

        async def gate():
            async with OA._gate(OA.TURN, OA.TURNS):
                pass

        async def home_stamp():
            await OA._home()
            await ttlcache.data_stamp()

        async def last_seen():
            await OA.db.owner_app_links.update_one(
                {"id": link["id"]}, {"$set": {"last_seen_at": link.get("last_seen_at")}}
            )

        async def rate():
            await enforce_rate_limit(f"ownerapp-lane1:{link['id']}", 10**9, 60)

        async def whole():
            agen = OA.turn()
            await agen.__anext__()
            d = await OA.device(req, None)
            await enforce_rate_limit(f"ownerapp-lane1w:{link['id']}", 10**9, 60)
            await agen.aclose()
            return d

        with cs.use_company(home, "bka3d lane1"):
            return {"turn_gate": await t(gate), "home_and_data_stamp": await t(home_stamp),
                    "still_on_user_company": await t(lambda: OA._still_on(home, user["id"])),
                    "full_key_check": await t(lambda: OA._check(req, home, key)),
                    "last_seen_write": await t(last_seen), "rate_limit_write": await t(rate),
                    "device_plus_reader": await t(whole)}  # fmt: skip

    R = asyncio.new_event_loop().run_until_complete(go())
    Path(a.out).write_text(json.dumps(R, indent=1))
    print(json.dumps(R))


if __name__ == "__main__":
    sys.exit(main())
