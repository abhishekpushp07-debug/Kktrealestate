"""EL2 JRN-808 timing (5 trials): lock at t0 through the sign-in API, then
- requesting: a signed-in tab reloads at t0 → curtain (Plan ≤ 2 s);
- idle: a signed-in, visible tab that does nothing → curtain via the 5-s lock pulse (≤ 7 s).
Usage: python pulse.py WEB API OUTDIR"""

import asyncio
import json
import os
import random
import sys
import time

import requests
from playwright.async_api import async_playwright

WEB, API, OUT = sys.argv[1].rstrip("/"), sys.argv[2].rstrip("/"), sys.argv[3]
LOCK, UNLOCK = "604917", "8273619405"
BY = {"x-rate-limit-bypass": os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", "")}


def staff(pin):
    ip = f"10.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 254)}"
    return requests.post(f"{API}/api/auth/staff/login", json={"code": "", "phone": "", "pin": pin},
                         headers={**BY, "X-Forwarded-For": f"{ip}, 172.69.59.121, 34.149.9.106"}, timeout=30)  # fmt: skip


async def signed_in(br, email):
    ctx = await br.new_context(viewport={"width": 1280, "height": 800}, extra_http_headers=BY)
    pg = await ctx.new_page()
    await pg.goto(WEB + "/login")
    await pg.fill("[data-testid=login-email-input]", email)
    await pg.fill("[data-testid=login-password-input]", os.environ["DEMO_PASSWORD"])
    await pg.click("[data-testid=login-submit-button]")
    await pg.wait_for_url(lambda u: "/login" not in u, timeout=60000)
    await pg.wait_for_load_state("networkidle", timeout=60000)
    return ctx, pg


async def until_white(pg, t0, limit=15):
    while time.time() - t0 < limit:
        if await pg.locator("[data-testid=curtain]").count():
            return round(time.time() - t0, 2)
        await asyncio.sleep(0.05)
    return None


async def main():
    out = []
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for _ in range(5):
            (c1, busy), (c2, idle) = await signed_in(br, "admin@kkt.in"), await signed_in(br, "accounts@kkt.in")
            await asyncio.sleep(random.uniform(0, 5))  # a random point in the idle tab's 5-s pulse cycle
            t0 = time.time()
            assert staff(LOCK).status_code == 409
            await busy.reload()
            req, idl = await asyncio.gather(until_white(busy, t0), until_white(idle, t0))
            out.append({"requesting_s": req, "idle_visible_s": idl, "idle_state": await idle.evaluate("document.visibilityState")})
            assert staff(UNLOCK).json() == {"unlocked": True}
            await c1.close(), await c2.close()
            await asyncio.sleep(3)
        await br.close()
    res = {"trials": out, "requesting_max_s": max(t["requesting_s"] or 99 for t in out),
           "idle_max_s": max(t["idle_visible_s"] or 99 for t in out)}  # fmt: skip
    print(json.dumps(res, indent=1))
    json.dump(res, open(os.path.join(OUT, "pulse.json"), "w"), indent=1)


asyncio.run(main())
