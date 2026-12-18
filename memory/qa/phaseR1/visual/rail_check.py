"""R1-V: after a jump to each step, the section's eyebrow/title is fully visible (not under the app bar or the rail)."""

import os
from playwright.sync_api import sync_playwright

URL = next(
    l.split("=", 1)[1].strip()
    for l in open("/app/frontend/.env")
    if l.startswith("REACT_APP_BACKEND_URL")
)
with sync_playwright() as p:
    b = p.chromium.launch()
    for vw, vh in ((1280, 800), (1440, 900), (390, 844)):
        pg = b.new_page(viewport={"width": vw, "height": vh})
        pg.goto(f"{URL}/login")
        pg.fill("input[type=email]", "admin@kkt.in")
        pg.fill("input[type=password]", os.environ["TEST_PASSWORD"])
        pg.keyboard.press("Enter")
        pg.wait_for_url("**/dashboard", timeout=30000)
        pg.goto(f"{URL}/reports/universal")
        pg.wait_for_selector("[data-testid=u-section-exec]", timeout=30000)
        pg.click("[data-testid=u-select-all]")
        pg.wait_for_selector("[data-testid=u-section-customers]", timeout=30000)
        steps = pg.eval_on_selector_all(
            "[data-testid^=u-step-]", "els => els.map(e => e.dataset.testid.slice(7))"
        )
        bad = []
        for s in steps:
            pg.click(f"[data-testid=u-step-{s}]")
            pg.wait_for_timeout(900)
            r = pg.evaluate(
                """k => { const h = document.querySelector(`[data-sec="${k}"] .u-sechead`).getBoundingClientRect();
                const rail = document.querySelector('[data-testid=u-rail]').getBoundingClientRect();
                const bar = document.querySelector('header').getBoundingClientRect();
                const mob = innerWidth < 768;
                const top = mob ? bar.bottom : Math.max(bar.bottom, rail.bottom);
                const bottom = mob ? rail.top : innerHeight;
                return {top: Math.round(top), head: Math.round(h.top), headBottom: Math.round(h.bottom), bottom: Math.round(bottom)} }""",
                s,
            )
            at_end = pg.evaluate(
                "innerHeight + scrollY >= document.documentElement.scrollHeight - 2"
            )
            if r["head"] < r["top"] or (r["headBottom"] > r["bottom"] and not at_end):
                bad.append((s, r))
        pad = pg.evaluate("""() => { const w = document.querySelector('[data-testid=universal-page]');
            return [parseFloat(getComputedStyle(w).paddingBottom), Math.round(document.querySelector('[data-testid=u-rail]').getBoundingClientRect().height)] }""")
        print(
            vw, "steps", len(steps), "covered", bad, "bottom padding / rail height", pad
        )
        pg.close()
    b.close()
