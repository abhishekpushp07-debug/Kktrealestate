"""MC4 REQ-1069 lab check: at 390 px the Cash band pages and Settings → Bookings have no sideways scroll; screenshots.
python tools/lab/mc4_390.py --web http://127.0.0.1:8098 --who TS7303:9876573003:582913 --booking <id> --out /tmp/mc4_390"""

import argparse
import asyncio
import json
from pathlib import Path


async def main(x):
    from playwright.async_api import async_playwright

    code, phone, pin = x.who.split(":")
    out, res = Path(x.out), {}
    out.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={"width": 390, "height": 844})
        await pg.goto(f"{x.web}/login", wait_until="networkidle")
        await pg.click('[data-testid="login-tab-staff"]')
        await pg.fill('[data-testid="staff-login-code"]', code)
        await pg.fill('[data-testid="staff-login-phone"]', phone)
        await pg.fill('[data-testid="staff-login-pin"]', pin)
        await pg.click('[data-testid="staff-login-submit"]')
        await pg.wait_for_url(lambda u: "/login" not in u, timeout=30000)
        await pg.wait_for_load_state("networkidle")
        for name, url, sel in (("booking", f"/bookings/{x.booking}", "cash-band"),
                               ("settings", "/settings", "booking-settings-card")):  # fmt: skip
            await pg.goto(x.web + url, wait_until="networkidle")
            el = pg.locator(f'[data-testid="{sel}"]')
            await el.wait_for(timeout=15000)
            await el.scroll_into_view_if_needed()
            sw = await pg.evaluate("() => document.documentElement.scrollWidth")
            box = await el.bounding_box()
            res[name] = {"shown": True, "scroll_width": sw, "no_sideways": sw <= 390, "width": box and box["width"],
                         "text": (await el.inner_text())[:200]}  # fmt: skip
            await pg.screenshot(path=str(out / f"{name}_390.png"))
        sw_el = pg.locator('[data-testid="booking-settings-cash-popup"]')
        res["settings"]["switch_row_h"] = (
            await pg.locator('[data-testid="booking-settings-card"] label').bounding_box()
        )["height"]
        res["settings"]["switch"] = await sw_el.get_attribute("data-state")
        await br.close()
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--web", required=True)
    ap.add_argument("--who", required=True)
    ap.add_argument("--booking", required=True)
    ap.add_argument("--out", required=True)
    asyncio.run(main(ap.parse_args()))
