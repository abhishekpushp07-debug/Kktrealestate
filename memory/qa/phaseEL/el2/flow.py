"""EL2-r1 flow (iteration_81 bug): browser A goes white by the pulse → unlock typed in browser B's PIN box →
A lifts by itself (server check) and A2 reloads → the sign-in page; while still locked a reload stays white.
Usage: python flow.py WEB API OUTDIR"""

import asyncio
import json
import os
import random
import sys
import time

import requests
from playwright.async_api import async_playwright
from pymongo import MongoClient

WEB, API, OUT = sys.argv[1].rstrip("/"), sys.argv[2].rstrip("/"), sys.argv[3]
LOCK, UNLOCK = "604917", "8273619405"
BY = {"x-rate-limit-bypass": os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", "")}
DB = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
R: dict = {}


def staff(pin):
    ip = f"10.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 254)}"
    return requests.post(f"{API}/api/auth/staff/login", json={"code": "", "phone": "", "pin": pin},
                         headers={**BY, "X-Forwarded-For": f"{ip}, 172.69.59.121, 34.149.9.106"}, timeout=30)  # fmt: skip


def set_codes():
    em, pw = os.environ["OWNER_BOOTSTRAP_EMAIL"].strip().lower(), os.environ["OWNER_BOOTSTRAP_PASSWORD"]
    t = requests.post(f"{API}/api/auth/login", json={"email": em, "password": pw}, headers=BY, timeout=30).json()["access_token"]
    r = requests.put(f"{API}/api/emergency-lock", json={"password": pw, "lock_code": LOCK, "unlock_code": UNLOCK},
                     headers={"Authorization": f"Bearer {t}", **BY}, timeout=60)  # fmt: skip
    assert r.status_code == 200, r.text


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


async def white(pg):
    return await pg.locator("[data-testid=curtain]").count() > 0


async def wait(pg, want_white, t0, limit=15):
    while time.time() - t0 < limit:
        if await white(pg) == want_white:
            return round(time.time() - t0, 2)
        await asyncio.sleep(0.1)
    return None


async def main():
    set_codes()
    tries0 = DB.el_tries.count_documents({})
    async with async_playwright() as p:
        br = await p.chromium.launch()
        (c1, a1), (c2, a2) = await signed_in(br, "admin@kkt.in"), await signed_in(br, "accounts@kkt.in")
        t0 = time.time()
        assert staff(LOCK).status_code == 409
        R["a1_white_by_pulse_s"], R["a2_white_by_pulse_s"] = await wait(a1, True, t0), await wait(a2, True, t0)
        await a2.reload()
        await asyncio.sleep(8)  # load check + one 5-s check: the server says 409
        R["locked_reload_stays_white"] = await white(a2)
        R["flag_while_locked"] = await a2.evaluate("sessionStorage.getItem('kkt.w')")
        cb = await br.new_context(viewport={"width": 1280, "height": 800}, extra_http_headers=BY)  # browser B
        b = await cb.new_page()
        await b.goto(WEB + "/login")
        await b.click("[data-testid=login-tab-staff]")
        await b.fill("[data-testid=staff-login-pin]", UNLOCK)
        t1 = time.time()
        await b.click("[data-testid=staff-login-submit]")
        await asyncio.sleep(1)
        R["b_screen_after_unlock_white"] = await white(b)
        await a2.reload()  # A2: reload right after the unlock
        R["a2_reload_white_gone_s"] = await wait(a2, False, t1)
        await a2.wait_for_selector("[data-testid=login-tabs]", timeout=20000)
        R["a2_on_sign_in_page"] = "/login" in a2.url
        R["a1_lifted_by_itself_s"] = await wait(a1, False, t1)  # A1: no reload, the 5-s server check
        await a1.wait_for_selector("[data-testid=login-tabs]", timeout=20000)
        R["a1_on_sign_in_page"] = "/login" in a1.url
        R["flags_after"] = [await pg.evaluate("sessionStorage.getItem('kkt.w')") for pg in (a1, a2)]
        await a1.screenshot(path=os.path.join(OUT, "a1-after-unlock.png"))
        R["el_tries_added"] = DB.el_tries.count_documents({}) - tries0  # only B's typed unlock, never A
        for c in (c1, c2, cb):
            await c.close()
        await br.close()
    R["PASS"] = (R["a1_white_by_pulse_s"] is not None and R["locked_reload_stays_white"] and R["flag_while_locked"] == "1"
                 and R["a2_on_sign_in_page"] and R["a1_on_sign_in_page"] and R["flags_after"] == [None, None]
                 and R["a1_lifted_by_itself_s"] is not None and R["a1_lifted_by_itself_s"] <= 7)  # fmt: skip
    print(json.dumps(R, indent=1))
    json.dump(R, open(os.path.join(OUT, "flow.json"), "w"), indent=1)


asyncio.run(main())
