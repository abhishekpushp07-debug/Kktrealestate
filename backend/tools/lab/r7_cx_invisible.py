"""R7 gate: the Site Reports (SitePe) pieces are invisible to a Standard-English (non-KKT) company: no menu item, no Reports card,
no Settings card, no role tab, no "Site Reports"/"SitePe" text on those screens, and every /api/site-reports route answers 404.
python tools/lab/r7_cx_invisible.py --web http://127.0.0.1:8098 --base http://127.0.0.1:8031 --who TS7303:9876573003:582913 --out F.json"""

import argparse
import asyncio
import json
import re

import requests

BYPASS = {"X-Rate-Limit-Bypass": "kkt-test-bypass-local"}
PIECES = '[data-testid="nav-site-reports"], [data-testid="hub-site-reports-card"], [data-testid="site-reports-settings"], ' \
         '[data-testid="role-tab-site-reports"], [data-testid="site-reports-page"]'  # fmt: skip


async def main():
    ap = argparse.ArgumentParser()
    for a in ("--web", "--base", "--who", "--out"):
        ap.add_argument(a, required=True)
    x = ap.parse_args()
    code, phone, pin = x.who.split(":")
    r = requests.post(
        f"{x.base}/api/auth/staff/login", json={"code": code, "phone": phone, "pin": pin}, headers=BYPASS, timeout=30
    )
    h = {**BYPASS, "Authorization": f"Bearer {r.json()['access_token']}"}
    api = {p: requests.request(m, f"{x.base}/api/site-reports{p}", headers=h, timeout=30).status_code
           for m, p in (("GET", "/me"), ("POST", "/open"), ("GET", "/settings"), ("GET", "/catalog"))}  # fmt: skip
    from playwright.async_api import async_playwright

    seen, words = {}, {}
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await (await br.new_context(viewport={"width": 1440, "height": 900})).new_page()
        await pg.goto(f"{x.web}/login", wait_until="networkidle")
        for t in ("login-tab-staff", "login-staff-tab", "staff-tab"):
            if await pg.locator(f'[data-testid="{t}"]').count():
                await pg.click(f'[data-testid="{t}"]')
        await pg.fill('[data-testid="staff-login-code"]', code)
        await pg.fill('[data-testid="staff-login-phone"]', phone)
        await pg.fill('[data-testid="staff-login-pin"]', pin)
        await pg.click('[data-testid="staff-login-submit"]')
        await pg.wait_for_url(lambda u: "/login" not in u, timeout=30000)
        for path in ("/dashboard", "/reports", "/settings", "/roles", "/site-reports"):
            await pg.goto(f"{x.web}{path}", wait_until="networkidle")
            await pg.wait_for_timeout(800)
            if path == "/roles" and await pg.locator("text=Super Admin").count():
                await pg.locator("text=Super Admin").first.click()
                await pg.wait_for_timeout(500)
            seen[path] = await pg.locator(PIECES).count()
            words[path] = re.findall(r"site reports|sitepe", (await pg.inner_text("body")).lower())
        await br.close()
    rep = {"who": code, "api": api, "pieces": seen, "words": words,
           "PASS": set(api.values()) == {404} and not any(seen.values()) and not any(words.values())}  # fmt: skip
    json.dump(rep, open(x.out, "w"), indent=1)
    print(json.dumps(rep))
    return 0 if rep["PASS"] else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
