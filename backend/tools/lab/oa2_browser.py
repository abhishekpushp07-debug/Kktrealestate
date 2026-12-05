"""phase-oa2 browser check (scratch servers only): Settings → Owner app → Report health for the Owner (1440 / 360 px) and
a Super Admin; the accounts role and TS7101 get no card. After tools/lab/oa2_lab.py on the same copy (PINs set).
python tools/lab/oa2_browser.py --web http://127.0.0.1:8099 --code KKT-CODE --shots DIR --out F.json"""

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

    async def health(pg, name, vw):
        btn = pg.locator('[data-testid="owner-app-report-health-btn"]')
        if not await btn.count():
            return None
        await btn.scroll_into_view_if_needed()
        await btn.click()
        await pg.wait_for_selector('[data-testid="owner-app-report-health-list"]', timeout=120000)
        rows = await pg.locator(
            '[data-testid^="owner-app-health-fin"], [data-testid^="owner-app-health-inv"], [data-testid^="owner-app-health-prj"]'
        ).all()
        rows = [r for r in rows if (await r.get_attribute("data-testid")).count("-") == 4]
        ticks = await pg.locator('[data-testid="owner-app-report-health-list"] [aria-label="matches"]').count()
        errs = await pg.locator('[data-testid^="owner-app-health-error-"]').count()
        ms = [
            await pg.locator(f'[data-testid="owner-app-health-ms-{c}"]').inner_text()
            for c in ("fin-1", "fin-2", "fin-3", "inv-1", "prj-1")
        ]
        await pg.locator('[data-testid="owner-app-report-health"]').scroll_into_view_if_needed()
        await pg.screenshot(path=os.path.join(x.shots, f"{name}.png"))
        width = await pg.evaluate("document.documentElement.scrollWidth")
        return {"rows": len(rows), "ticks": ticks, "errors": errs, "ms": ms, "scroll_w": width, "vw": vw}

    def ok(h):
        return (
            bool(h)
            and h["rows"] == 5
            and h["ticks"] == 5
            and h["errors"] == 0
            and all(m.endswith(" ms") for m in h["ms"])
            and h["scroll_w"] <= h["vw"]
        )

    async with async_playwright() as p:
        br = await p.chromium.launch()
        for vw in (1440, 360):
            ctx, pg = await login(br, vw, staff=(x.code, "9000000001", "582913"))
            h = await health(pg, f"owner_report_health_{vw}", vw)
            res.append(
                {"name": f"JRN-660 Owner: Report health shows 5 rows ✓, ms, no error at {vw}px", "ok": ok(h), "info": h}
            )
            await ctx.close()
        ctx, pg = await login(br, 1440, mail="admin@kkt.in")
        h = await health(pg, "superadmin_report_health_1440", 1440)
        res.append({"name": "JRN-660 Super Admin can run Report health", "ok": ok(h), "info": h})
        await ctx.close()
        for who, kw in (
            ("accounts", {"mail": "accounts@kkt.in"}),
            ("TS7101", {"staff": ("TS7101", "9876571001", "582913")}),
        ):
            ctx, pg = await login(br, 1440, **kw)
            n = await pg.locator(
                '[data-testid="owner-app-report-health-btn"], [data-testid="owner-app-settings"]'
            ).count()
            await pg.screenshot(path=os.path.join(x.shots, f"{who}_settings_1440.png"))
            res.append({"name": f"JRN-660 {who}: no Owner app card, no Report health", "ok": n == 0, "info": n})
            await ctx.close()
        await br.close()
    json.dump(res, open(x.out, "w"), indent=1)
    for r in res:
        print(("PASS " if r["ok"] else "FAIL ") + r["name"], "" if r["ok"] else r["info"])
    return 0 if all(r["ok"] for r in res) else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
