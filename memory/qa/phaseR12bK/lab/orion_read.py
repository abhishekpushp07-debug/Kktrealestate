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
        p = (await c.get("/api/projects/414ae789-e1cb-446b-ae5f-68ea8d373a4b")).json()
        b = [x for x in p.get("blocks", []) if x.get("name") == "Orion"][0]
        print(json.dumps({"version": server.VERSION, "stages": len(b.get("construction_stages") or []),
                          "has_key": "construction_stages" in b, "card_next": (p.get("card") or {}).get("next")}))  # fmt: skip


asyncio.run(main())
