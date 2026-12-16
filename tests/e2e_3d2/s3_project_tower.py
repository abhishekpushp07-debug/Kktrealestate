from h import *


async def body(page):
    await page.goto(open("/tmp/3d2_project_url").read())
    await page.wait_for_timeout(3000)
    await page.get_by_test_id("structure-add-tower").click()
    dlg = page.get_by_test_id("tower-dialog")
    await dlg.wait_for()
    await page.get_by_test_id("tower-name").fill("tscheck-3d2-Olive")
    await page.wait_for_timeout(300)
    await page.get_by_test_id("tower-code").fill("OLV")
    print("TOWER CODE", await page.get_by_test_id("tower-code").input_value())
    print(
        "template value:",
        await page.get_by_test_id("tower-template-trigger").inner_text(),
    )
    await page.get_by_test_id("tower-floors").fill("3")
    await page.get_by_test_id("tower-floor-template-trigger").click()
    await page.wait_for_timeout(400)
    o = page.locator('[data-testid^="tower-floor-template-opt-"]')
    print("FLOOR TPL OPTS", (await o.all_inner_texts())[:8])
    await o.filter(has_text="tscheck-3d2-FT").first.click()
    await page.wait_for_timeout(500)
    print("DIALOG:", (await dlg.inner_text()).replace("\n", " | ")[:900])
    bb = await dlg.bounding_box()
    print("DLG BOX", bb)
    await shot(page, "05-tower-dialog")
    await page.get_by_test_id("tower-save").click()
    await page.wait_for_timeout(1500)
    if await page.get_by_test_id("tower-warnings-ok").count():
        print("WARNINGS:", await page.get_by_test_id("tower-warnings").inner_text())
        await shot(page, "05-tower-warnings")
        await page.get_by_test_id("tower-warnings-ok").click()
    await page.wait_for_timeout(4000)
    print("TOASTS", await toasts(page))
    print("dialog open:", await dlg.count())
    if await page.get_by_test_id("tower-error").count():
        print("TOWER ERROR", await page.get_by_test_id("tower-error").inner_text())
    await shot(page, "05-tower-created")
    print("\n".join((await tids(page, "main", "^structure-tower|^flat-chip"))[:20]))


asyncio.run(run(body))
