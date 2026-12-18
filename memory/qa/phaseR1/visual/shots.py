"""R1-V evidence: Universal screens in Night Elite + Calm Light (desktop 1440 + mobile 390). Usage: python shots.py"""

import os
import sys

from playwright.sync_api import sync_playwright

URL = next(
    l.split("=", 1)[1].strip()
    for l in open("/app/frontend/.env")
    if l.startswith("REACT_APP_BACKEND_URL")
)
OUT = "/app/memory/qa/phaseR1/visual"
PW = os.environ["TEST_PASSWORD"]
only = sys.argv[1:] or None


def theme(pg, t):
    pg.evaluate(f"document.documentElement.dataset.theme = '{t}'")
    pg.wait_for_timeout(250)


def shot(pg, name):
    pg.screenshot(path=f"{OUT}/screen_{name}.png", full_page=False)
    print("saved", name)


with sync_playwright() as p:
    b = p.chromium.launch()
    for vw, vh, tag in ((1440, 900, "desktop"), (390, 844, "mobile")):
        ctx = b.new_context(viewport={"width": vw, "height": vh}, device_scale_factor=1)
        pg = ctx.new_page()
        pg.goto(f"{URL}/login")
        pg.fill("input[type=email]", "admin@kkt.in")
        pg.fill("input[type=password]", PW)
        pg.keyboard.press("Enter")
        pg.wait_for_url("**/dashboard", timeout=30000)
        for t, tn in (("night", "night"), ("day", "light")):
            pg.goto(f"{URL}/reports")
            pg.wait_for_timeout(1500)
            theme(pg, t)
            shot(pg, f"{tag}_{tn}_01_hub")
            pg.goto(f"{URL}/reports/universal")
            pg.wait_for_selector("[data-testid=u-section-exec]", timeout=30000)
            pg.click("[data-testid=u-select-all]")
            pg.wait_for_selector("[data-testid=u-section-customers]", timeout=30000)
            pg.wait_for_timeout(800)
            theme(pg, t)
            shot(pg, f"{tag}_{tn}_02_builder_all")
            pg.locator("[data-testid=u-book]").scroll_into_view_if_needed()
            pg.wait_for_timeout(300)
            shot(pg, f"{tag}_{tn}_03_action_tiles")
            pg.click("[data-testid=u-step-exec]")
            pg.wait_for_timeout(1200)
            shot(pg, f"{tag}_{tn}_04_exec_kpis_rail")
            pg.click("[data-testid=u-step-money]")
            pg.wait_for_timeout(1200)
            shot(pg, f"{tag}_{tn}_05_money_waterfall")
            pg.click("[data-testid=u-step-inventory]")
            pg.wait_for_timeout(1200)
            shot(pg, f"{tag}_{tn}_06_inventory")
            pg.click("[data-testid=u-seg-compared]")
            pg.wait_for_selector("[data-testid=u-kpi-chg-received]", timeout=30000)
            pg.locator("[data-testid=u-compare-scale]").scroll_into_view_if_needed()
            shot(pg, f"{tag}_{tn}_07_compared_toggle")
            pg.click("[data-testid=u-seg-this]")
            pg.locator("[data-testid=u-section-exec]").scroll_into_view_if_needed()
            pg.wait_for_timeout(600)
            pg.click("[data-testid=u-kpi-total_due]")
            pg.wait_for_timeout(2000)
            shot(pg, f"{tag}_{tn}_08_kpi_drill")
            pg.keyboard.press("Escape")
            for i, r in enumerate(
                ("company-summary", "tower-complete", "dues-list", "method-analysis"), 9
            ):
                pg.goto(f"{URL}/reports/universal?report={r}")
                pg.wait_for_selector(f"[data-testid=u-report-{r}]", timeout=30000)
                pg.wait_for_timeout(900)
                theme(pg, t)
                pg.locator(f"[data-testid=u-report-{r}]").scroll_into_view_if_needed()
                shot(pg, f"{tag}_{tn}_{i:02d}_{r}")
        ctx.close()
    b.close()
