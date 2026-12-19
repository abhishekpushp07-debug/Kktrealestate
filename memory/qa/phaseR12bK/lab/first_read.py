"""R12b-K: tower Orion's stages on the project page, in-process, NO startup (same data, code only)."""

import asyncio
import json
import os
import sys

sys.path.insert(0, os.getcwd())
from tools._env import DEMO_PASSWORD, bind_db  # noqa: E402

bind_db(os.environ["R12BK_DB"])
import httpx  # noqa: E402
import server  # noqa: E402


async def main():
    t = httpx.ASGITransport(app=server.app)
    async with httpx.AsyncClient(transport=t, base_url="http://127.0.0.1:8099") as c:
        r = await c.post("/api/auth/login", json={"email": "admin@kkt.in", "password": DEMO_PASSWORD},
                         headers={"X-Rate-Limit-Bypass": os.environ["LOGIN_RATE_LIMIT_BYPASS_TOKEN"]})  # fmt: skip
        c.headers["Authorization"] = "Bearer " + r.json()["access_token"]
        its = (await c.get("/api/bookings", params={"page_size": 5})).json()["items"]
        print(json.dumps({"version": server.VERSION, "first": [(i["booking_number"], i.get("booking_date"), i.get("created_at", "")[:19]) for i in its[:3]]}))


asyncio.run(main())
