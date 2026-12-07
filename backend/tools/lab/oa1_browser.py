"""phase-oa1 browser check (scratch servers only): Settings → Owner app at 1440 and 360 px for the Owner (acts) and a
Super Admin (read-only), the Owner approving a pending phone in the browser, and no card for TS7101.
python tools/lab/oa1_browser.py --web http://127.0.0.1:8098 --code KKT-CODE --shots DIR --out F.json"""

import argparse
import asyncio
import json
import os

from playwright.async_api import async_playwright


async def main():
    ap = argparse.ArgumentParser()
    for k in ("web", "code", "shots", "out"):
        ap.add_argument("--" + k, required=True)
    x = ap.parse_args()
    os.makedirs(x.shots, exist_ok=True)
    res = []

    async def login(br, vw, staff=None, mail=None):
        ctx = await br.new_context(viewport={"width": vw, "height": 900})
        pg = await ctx.new_page()
        await pg.goto(f"{x.web}/login", wait_until="networkidle")
        if staff:
            for t in ("login-tab-staff", "login-staff-tab", "staff-tab"):
                if await pg.locator(f'[data-testid="{t}"]').count():
                    await pg.click(f'[data-testid="{t}"]')
            await pg.fill('[data-testid="staff-login-code"]', staff[0])
            await pg.fill('[data-testid="staff-login-phone"]', staff[1])
            await pg.fill('[data-testid="staff-login-pin"]', staff[2])
            await pg.click('[data-testid="staff-login-submit"]')
        else:
            if not await pg.locator('[data-testid="login-email-input"]').is_visible():
                await pg.get_by_role("tab", name="Email").click()
            await pg.fill('[data-testid="login-email-input"]', mail)
            await pg.fill('[data-testid="login-password-input"]', os.environ["TEST_PASSWORD"])
            await pg.click('[data-testid="login-submit-button"]')
        await pg.wait_for_url(lambda u: "/login" not in u, timeout=30000)
        await pg.goto(f"{x.web}/settings", wait_until="networkidle")
        return ctx, pg

    async def card(pg, name):
        loc = pg.locator('[data-testid="owner-app-settings"]')
        if not await loc.count():
            return None
        await loc.scroll_into_view_if_needed()
        await pg.screenshot(path=os.path.join(x.shots, f"{name}.png"))
        box = await loc.bounding_box()
        width = await pg.evaluate("document.documentElement.scrollWidth")
        return {"box_w": round(box["width"]), "page_scroll_w": width}

    async with async_playwright() as p:
        br = await p.chromium.launch()
        for vw in (1440, 360):
            ctx, pg = await login(br, vw, staff=(x.code, "9000000001", "582913"))
            c = await card(pg, f"owner_{vw}")
            acts = await pg.locator('[data-testid^="owner-app-approve-"]').count()
            res.append(
                {
                    "name": f"Owner sees the card with Approve at {vw}px, no sideways scroll",
                    "ok": bool(c) and acts > 0 and c["page_scroll_w"] <= vw,
                    "info": c,
                }
            )
            if vw == 1440 and acts:
                await pg.locator('[data-testid^="owner-app-approve-"]').first.click()
                await pg.wait_for_timeout(1200)
                left = await pg.locator('[data-testid^="owner-app-approve-"]').count()
                await card(pg, "owner_after_approve_1440")
                res.append(
                    {
                        "name": "Owner approves a pending phone in the browser",
                        "ok": left == acts - 1,
                        "info": [acts, left],
                    }
                )
            await ctx.close()
            ctx, pg = await login(br, vw, mail="admin@kkt.in")
            c = await card(pg, f"superadmin_{vw}")
            btns = await pg.locator(
                ", ".join(f'[data-testid^="owner-app-{w}-"]' for w in ("approve", "revoke", "reject", "rename"))
            ).count()
            ro = await pg.locator('[data-testid="owner-app-read-only"]').count()
            res.append(
                {
                    "name": f"Super Admin sees both lists read-only at {vw}px",
                    "ok": bool(c) and btns == 0 and ro == 1,
                    "info": [c, btns, ro],
                }
            )
            await ctx.close()
        ctx, pg = await login(br, 1440, staff=("TS7101", "9876571001", "582913"))
        body = await pg.inner_text("body")
        n = await pg.locator('[data-testid="owner-app-settings"]').count()
        res.append(
            {
                "name": "TS7101 Settings: no Owner app card and no words",
                "ok": n == 0 and "Owner app" not in body and "हिंदू" not in body,
                "info": n,
            }
        )
        await ctx.close()
        await br.close()
    json.dump(res, open(x.out, "w"), indent=1)
    for r in res:
        print("PASS" if r["ok"] else "FAIL", r["name"], "" if r["ok"] else r["info"])
    return 0 if all(r["ok"] for r in res) else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
