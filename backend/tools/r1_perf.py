"""R1 timing on any copy, in-process (no start-up tasks): the four reports and every section, best of 3 (warm).
Usage: R1_BASE=<preview url> python -m tools.r1_perf --db kkt_volume"""

import argparse
import asyncio
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


async def main(dbname: str):
    os.environ["DB_NAME"] = dbname
    import httpx

    import server

    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=server.app), base_url=os.environ["R1_BASE"], timeout=600
    ) as c:
        tok = (
            await c.post("/api/auth/login", json={"email": "admin@kkt.in", "password": os.environ["TEST_PASSWORD"]})
        ).json()["access_token"]
        h = {"Authorization": f"Bearer {tok}"}
        await c.post("/api/universal/run", json={"preset": "project"}, headers=h)
        out = {}
        for k in ("company-summary", "tower-complete", "dues-list", "method-analysis"):
            out[k] = min(
                [
                    (await c.post(f"/api/universal/reports/{k}", json={"filters": {}}, headers=h)).json()["ms"]
                    for _ in range(3)
                ]
            )
        meta = (await c.get("/api/universal/meta", headers=h)).json()
        for s in meta["sections"]:
            out["section:" + s["key"]] = min(
                [
                    (await c.post("/api/universal/run", json={"sections": [s["key"]]}, headers=h)).json()["ms"]
                    for _ in range(3)
                ]
            )
    print(json.dumps({"db": dbname, "max_ms": max(out.values()), "ms": out}))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    from tools._env import bind_db

    name = bind_db(ap.parse_args().db)
    asyncio.run(main(name))
