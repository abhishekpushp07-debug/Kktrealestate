# 3D1 setup: mark stages complete on Construction screen (before booking) so booking + stage bills share a due date
from h import *
import sys

WANT = sys.argv[1:] or ["tscheck-3d1-Booking", "tscheck-3d1-Casting"]


async def body(page):
    pid = open("/tmp/3d1_project_url").read().split("/projects/")[1].split("?")[0]
    for st in WANT:
        await page.goto(BASE + "/")
        await page.get_by_test_id("nav-construction").click()
        await page.wait_for_timeout(2500)
        await page.get_by_test_id("cu-project-trigger").click()
        await page.wait_for_timeout(400)
        await page.get_by_test_id(f"cu-project-opt-{pid}").dispatch_event("click")
        await page.wait_for_timeout(1500)
        t = await page.get_by_test_id("cu-tower-trigger").inner_text()
        if "Olive" not in t:
            await page.get_by_test_id("cu-tower-trigger").click()
            await page.wait_for_timeout(400)
            await (
                page.locator('[data-testid^="cu-tower-opt-"]')
                .filter(has_text="tscheck-3d1-Olive")
                .first.dispatch_event("click")
            )
        await page.wait_for_timeout(3000)
        await page.get_by_test_id("cs-stage-select-trigger").click()
        await page.wait_for_timeout(400)
        opts = page.locator('[data-testid^="cs-stage-select-opt-"]')
        print("STAGE OPTS", await opts.all_inner_texts())
        o = opts.filter(has_text=st)
        if not await o.count():
            print("not offered:", st)
            await page.keyboard.press("Escape")
            continue
        await o.first.click()
        await page.get_by_test_id("cs-mark-btn").click()
        dlg = page.get_by_test_id("cs-confirm-dialog")
        await dlg.wait_for()
        await page.wait_for_timeout(2500)
        print("DIALOG:", (await dlg.inner_text()).replace("\n", " | ")[:500])
        await page.get_by_test_id("cs-confirm-btn").click()
        await page.wait_for_timeout(4000)
        print("TOASTS", st, await toasts(page))
    await shot(page, "a4-after-stages")


asyncio.run(run(body))
