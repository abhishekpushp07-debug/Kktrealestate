from h import *


async def body(page):
    await page.goto(BASE + "/reports/universal?report=dues-list")
    await page.get_by_test_id("universal-page").wait_for(timeout=30000)
    await page.wait_for_timeout(5000)
    rt = page.get_by_test_id("u-report-ties")
    print("u-report-ties:", (await rt.inner_text()) if await rt.count() else "MISSING")
    await shot(page, "14a-dues-list")
    await page.get_by_test_id("u-f-project-trigger").click()
    await page.wait_for_timeout(500)
    await (
        page.locator('[data-testid^="u-f-project-opt-"]')
        .filter(has_text="tscheck-3d2-Project")
        .first.dispatch_event("click")
    )
    await page.wait_for_timeout(5000)
    txt = await page.get_by_test_id("universal-page").inner_text()
    print(
        "has BK-2627-3326:",
        "BK-2627-3325" in txt,
        "| has cust:",
        "tscheck-3d2-Cust" in txt,
    )
    i = txt.find("tscheck-3d2-Cust")
    print("ROW:", txt[max(0, i - 200) : i + 400].replace("\n", " | "))
    print(
        "u-report-ties filtered:",
        (await rt.inner_text()) if await rt.count() else "MISSING",
    )
    i = txt.find("Ties")
    print("META:", txt[max(0, i - 200) : i + 80].replace("\n", " | "))
    await shot(page, "14b-dues-list-filtered")
    # book mode
    await page.goto(BASE + "/reports/universal")
    await page.get_by_test_id("universal-page").wait_for(timeout=30000)
    await page.wait_for_timeout(6000)
    ut = page.get_by_test_id("u-ties")
    print(
        "u-ties (book mode):",
        (await ut.inner_text()) if await ut.count() else "MISSING",
    )
    await shot(page, "14c-universal-book")


asyncio.run(run(body))
