"""R12b-K Q-1685 root cause: booking detail + project page timed in-process (no network, no background loops)."""

import asyncio
import json
import os
import statistics
import sys
import time

sys.path.insert(0, os.getcwd())
from tools._env import DEMO_PASSWORD, bind_db  # noqa: E402

bind_db(os.environ["R12BK_DB"])
import httpx  # noqa: E402
import server  # noqa: E402


async def main():
    t = httpx.ASGITransport(app=server.app)
    async with server.app.router.lifespan_context(server.app), httpx.AsyncClient(transport=t, base_url="http://127.0.0.1:8099") as c:
        for _ in range(600):
            h = (await c.get("/api/health")).json()
            if (h.get("startup") or {}).get("done"):
                break
            await asyncio.sleep(1)
        await asyncio.sleep(20)
        r = await c.post("/api/auth/login", json={"email": "admin@kkt.in", "password": DEMO_PASSWORD}, headers={"X-Rate-Limit-Bypass": os.environ["LOGIN_RATE_LIMIT_BYPASS_TOKEN"]})
        c.headers["Authorization"] = "Bearer " + r.json()["access_token"]
        pid = (await c.get("/api/projects", params={"page_size": 5})).json()["items"][0]["id"]
        bk = (await c.get("/api/bookings", params={"page_size": 5})).json()["items"][0]["id"]
        out = {}
        for s, p in (("booking detail", f"/api/bookings/{bk}"), ("project page", f"/api/projects/{pid}")):
            ms = []
            for i in range(620):
                t0 = time.perf_counter()
                r = await c.get(p)
                ms.append((time.perf_counter() - t0) * 1000)
                assert r.status_code == 200, r.text[:200]
            v = sorted(ms[20:])
            out[s] = {"p50": round(statistics.median(v), 2), "p95": round(v[int(len(v) * 0.95)], 2), "p99": round(v[int(len(v) * 0.99)], 2)}
        print(json.dumps({"version": server.VERSION, **out}))


asyncio.run(main())
